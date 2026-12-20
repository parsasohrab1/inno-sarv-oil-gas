import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import least_squares
import time

start_time = time.time()

# Constants
R  = 8.314462618
kb = 1.380649e-23
h  = 6.62607015e-34
P  = 101325.0
EPS = 1e-20
EPS_K = 1e-300

# Experimental data
y_CH4_in = 0.0040
y_O2_in  = 0.0952
Wcat = 0.050  # Amount of cat in grams
T_feed = 293.15  # K
Q_ml_min = 25  # mL/min at 20 C
Q_m3_s = (Q_ml_min * 1e-6) / 60  # m3/s
F_tot_in = P * Q_m3_s / (R * T_feed)  # mol/s
F_CH4_in = y_CH4_in * F_tot_in  # mol/s
nPd_exposed_per_g = 9.7497e-06  # Based on the particle size of 5.4 nm from TEM

datasets = [
    {"file": "PdOcts320_data.csv", "T": 320.0 + 273.15, "label": "320 °C"},
    {"file": "PdOcts340_data.csv", "T": 340.0 + 273.15, "label": "340 °C"},
    {"file": "PdOcts360_data.csv", "T": 360.0 + 273.15, "label": "360 °C"}]

temp_colors = {
    "320 °C": "lightgrey",   # Color of each temperature
    "340 °C": "grey",
    "360 °C": "dimgrey"}

for ds in datasets:
    arr = pd.read_csv(ds["file"], header=None, encoding="utf-8-sig").values
    ds["t_h"]  = arr[:, 0].astype(float)       # Hours
    ds["x_exp"] = arr[:, 1].astype(float) / 100 # Conversion fraction


# Local partial pressures as function of local conversion x
def local_pressures(x):
    y_CH4 = y_CH4_in * (1 - x)
    y_O2  = y_O2_in  - 2 * y_CH4_in * x

    y_CH4 = np.clip(y_CH4, 0, None)
    y_O2  = np.clip(y_O2,  0, None)

    p_CH4 = P * np.maximum(y_CH4, EPS)
    p_O2  = P * np.maximum(y_O2,  EPS)

    return p_CH4, p_O2

def precompute_rate_terms(t_h, T, params):
    A_slow, k_slow, A_fast, k_fast = params

    # This data changes for each catalyst and it is based on the fitting
    # of the micro-kinetic modeling using equation M4
    dHa    = -2.21849662e5
    dH2b_0 =  2.976e5
    dH9    = -5.08e4
    dH     =  5.888e4

    dSa    = -1.31463812e2
    dS2b_0 =  1.09094941e0
    dS9    = -7.52e-1
    dS     = -1.936e2

    def safe_exp(z):
        return np.exp(np.clip(z, -700, 700))

    # Fixed thermodynamics based on the model
    Ka  = safe_exp(-(dHa - T * dSa) / (R * T))
    K9  = safe_exp(-(dH9 - T * dS9) / (R * T))

    # Slow deactivation: lattice-lattice oxygen-transfer availability
    K2b0 = safe_exp(-((dH2b_0 - T * dS2b_0) / (R * T)))
    deac_slow = A_slow + (1 - A_slow) * safe_exp(-k_slow * t_h)
    K2b = K2b0 * deac_slow

    # Fast initial transient PdOx overoxidation, lack of unsaturated sites, etc.
    k = (kb * T / h) * safe_exp(-(dH - T * dS) / (R * T))
    deac_fast = A_fast * safe_exp(-k_fast * t_h)
    k = k * deac_fast

    Ka  = max(Ka,  EPS_K)
    K2b = max(K2b, EPS_K)
    K9  = max(K9,  EPS_K)

    pre_Ka_K2b = max(np.sqrt(Ka * K2b), EPS_K)
    pre_K9     = max(np.sqrt(K9), EPS_K)

    return k, pre_Ka_K2b, pre_K9

def x_outlet(t_h, T, params, Nsteps=100):
    # Integral kinetics due to relatively high conversion
    dW = Wcat / Nsteps
    alpha = (nPd_exposed_per_g / F_CH4_in) * dW

    k, pre_Ka_K2b, pre_K9 = precompute_rate_terms(t_h, T, params)

    x = 0.0

    for _ in range(Nsteps):
        y_CH4 = y_CH4_in * (1 - x)
        y_O2  = y_O2_in  - 2 * y_CH4_in * x

        if y_CH4 < 0:
            y_CH4 = 0
        if y_O2 < 0:
            y_O2 = 0

        p_CH4 = P * max(y_CH4, EPS)
        p_O2  = P * max(y_O2,  EPS)
        spO2  = np.sqrt(p_O2)

        A = (pre_Ka_K2b * spO2) / pre_K9
        B = 1 / (pre_Ka_K2b * pre_K9 * spO2)

        r_site = k * p_CH4 * (1 / (1 + A)) * (1 / (1 + B))

        if r_site < EPS:
            r_site = EPS

        x += alpha * r_site

        if x < 0:
            x = 0
        if x > 0.999999:
            x = 0.999999

    return x


def residuals(params):
    res = []

    for ds in datasets:
        T = ds["T"]
        w = 1 / np.sqrt(len(ds["t_h"]))  # Equalize dataset influence

        for t_h, x_exp in zip(ds["t_h"], ds["x_exp"]):
            x_mod = x_outlet(t_h, T, params)
            res.append(w * (x_mod - x_exp))

    return np.array(res)

# Fit params = [A_slow (-), k_slow (1/h), A_fast (-), k_fast (1/h)]
x0 = np.array([0.4, 0.05, 1.0, 2.0])       # Original initial guess
lb = np.array([0.0, 1e-6, 0.0, 1e-6])      # Lower bounds
ub = np.array([1.0, 5.0, 20.0, 50.0])      # Upper bounds

# Multi-start fitting section, the initial guesses will
def generate_initial_guesses(n_starts, lb, ub, seed=123):
    rng = np.random.default_rng(seed)
    guesses = []

    for _ in range(n_starts):
        guess = np.empty_like(lb)

        # A_slow: dimensionless, sample linearly
        guess[0] = rng.uniform(lb[0], ub[0])

        # k_slow: rate constant, sample log-uniformly
        guess[1] = 10 ** rng.uniform(np.log10(lb[1]), np.log10(ub[1]))

        # A_fast: dimensionless scale factor, sample linearly
        guess[2] = rng.uniform(lb[2], ub[2])

        # k_fast: rate constant, sample log-uniformly
        guess[3] = 10 ** rng.uniform(np.log10(lb[3]), np.log10(ub[3]))

        guesses.append(guess)

    return np.array(guesses)

n_starts = 100 # Number of different starts
max_nfev_ms = 2000 # Maximum number of times it calls residuals

x0_random = generate_initial_guesses(n_starts, lb, ub, seed=123)

# Include your original initial guess as the first run
x0_list = np.vstack([x0, x0_random])

fit_results = []

for i, x0_i in enumerate(x0_list):

    fit_i = least_squares(
        residuals,
        x0_i,
        bounds=(lb, ub),
        max_nfev=max_nfev_ms,
        loss="soft_l1",
        f_scale=0.02)

    fit_results.append({
        "start_index": i,
        "x0": x0_i,
        "fit": fit_i,
        "params": fit_i.x,
        "cost": fit_i.cost,
        "RSS": np.sum(fit_i.fun**2),
        "nfev": fit_i.nfev,
        "success": fit_i.success,
        "message": fit_i.message})


# Sort by robust cost, because this is what least_squares minimized
fit_results_sorted = sorted(fit_results, key=lambda d: d["cost"])

best_result = fit_results_sorted[0]
fit = best_result["fit"]
popt = fit.x

RSS = np.sum(fit.fun**2)

print("\nBest result from multi-start fitting")
print("-----------------------------------")
print("Best start index =", best_result["start_index"])
print("Initial guess =", best_result["x0"])
print("Best-fit parameters [A_slow, k_slow, A_fast, k_fast] =", popt)
print("Robust cost =", fit.cost)
print("RSS (sum of squared residuals) =", RSS)
print("Number of function evaluations =", fit.nfev)
print("Success =", fit.success)
print("Message =", fit.message)

print("\nTop 10 multi-start results:")
for r in fit_results_sorted[:10]:
    print(
        f"start={r['start_index']:3d}, "
        f"cost={r['cost']:.6e}, "
        f"RSS={r['RSS']:.6e}, "
        f"nfev={r['nfev']:5d}, "
        f"success={r['success']}, "
        f"params={r['params']}")

# Save all multi-start results to CSV
multi_start_summary = pd.DataFrame({
    "start_index": [r["start_index"] for r in fit_results_sorted],
    "cost": [r["cost"] for r in fit_results_sorted],
    "RSS": [r["RSS"] for r in fit_results_sorted],
    "nfev": [r["nfev"] for r in fit_results_sorted],
    "success": [r["success"] for r in fit_results_sorted],
    "A_slow": [r["params"][0] for r in fit_results_sorted],
    "k_slow": [r["params"][1] for r in fit_results_sorted],
    "A_fast": [r["params"][2] for r in fit_results_sorted],
    "k_fast": [r["params"][3] for r in fit_results_sorted],
    "x0_A_slow": [r["x0"][0] for r in fit_results_sorted],
    "x0_k_slow": [r["x0"][1] for r in fit_results_sorted],
    "x0_A_fast": [r["x0"][2] for r in fit_results_sorted],
    "x0_k_fast": [r["x0"][3] for r in fit_results_sorted],})

multi_start_summary.to_csv("PdOcts_multistart_fit_results.csv", index=False)
print("\nSaved multi-start results to PdOcts_multistart_fit_results.csv")

# Plots and summary

summary_lines = []

summary_lines.append("Global fit across 3 temperatures (integral PFR model)\n")
summary_lines.append("Multi-start robust least-squares fitting\n\n")
summary_lines.append(f"Number of random starts = {n_starts}\n")
summary_lines.append(f"Maximum function evaluations per start = {max_nfev_ms}\n")
summary_lines.append(f"Best start index = {best_result['start_index']}\n")
summary_lines.append(f"Best initial guess = {best_result['x0']}\n")
summary_lines.append(
    f"Best-fit params [A_slow (-), k_slow (1/h), A_fast (-), k_fast (1/h)] = {popt}\n")
summary_lines.append(f"Robust cost = {fit.cost}\n")
summary_lines.append(f"RSS (sum of squared residuals) = {RSS}\n")
summary_lines.append(f"Number of function evaluations for best fit = {fit.nfev}\n")
summary_lines.append(f"Success = {fit.success}\n")
summary_lines.append(f"Message = {fit.message}\n\n")

summary_lines.append("Top 10 multi-start results:\n")
for r in fit_results_sorted[:10]:
    summary_lines.append(
        f"start={r['start_index']:3d}, "
        f"cost={r['cost']:.6e}, "
        f"RSS={r['RSS']:.6e}, "
        f"nfev={r['nfev']:5d}, "
        f"success={r['success']}, "
        f"params={r['params']}\n")

summary_lines.append("\n")

TOF_all_exp = []
TOF_all_pred = []
t_all = []

for ds in datasets:
    t = ds["t_h"]
    T = ds["T"]
    label = ds["label"]

    # Predicted outlet conversion from PFR model
    x_pred = np.array([x_outlet(ti, T, popt) for ti in t])
    x_exp  = np.clip(ds["x_exp"], 0.0, 0.999999)

    # Convert conversion to TOF using integral relation:
    # TOF = (F_CH4_in * X_out) / (Wcat * nPd_exposed_per_g)
    TOF_pred = (F_CH4_in * x_pred) / (Wcat * nPd_exposed_per_g)
    TOF_exp  = (F_CH4_in * x_exp)  / (Wcat * nPd_exposed_per_g)

    TOF_all_exp.append(TOF_exp)
    TOF_all_pred.append(TOF_pred)
    t_all.append(t)

    # Errors
    err_x_abs = np.abs(x_pred - x_exp)
    rmse_x = np.sqrt(np.mean((x_pred - x_exp) ** 2))
    mae_x  = np.mean(err_x_abs)

    err_TOF_pct = np.abs(1 - TOF_exp / np.maximum(TOF_pred, EPS)) * 100
    mean_err_TOF = np.mean(err_TOF_pct)

    c = temp_colors.get(label, "cornflowerblue")

    # Conversion vs time
    plt.figure()
    plt.scatter(
        t,
        100 * x_exp,
        c=c,
        edgecolor="black",
        linewidth=0.5,
        s=50,
        alpha=0.8,
        label="Experimental")
    plt.plot(
        t,
        100 * x_pred,
        ":",
        color="black",
        linewidth=2.0,
        label="Model")
    plt.xlabel("Time (h)")
    plt.ylabel("Methane conversion (%)")
    plt.title(rf"Pd/CeO$_2$ nano-octahedrons ({label})")
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(f"PdOcts_PFR_Xfit_{label}.tiff", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    # TOF vs time
    plt.figure()
    plt.scatter(
        t,
        TOF_exp,
        c=c,
        edgecolor="black",
        linewidth=0.5,
        s=50,
        alpha=0.8,
        label="Experimental")
    plt.plot(
        t,
        TOF_pred,
        ":",
        color="black",
        linewidth=2.0,
        label="Model")
    plt.xlabel("Time (h)")
    plt.ylabel("TOF (mol CH₄ oxidized / mol exposed Pd ⋅ s)")
    plt.title(rf"Pd/CeO$_2$ nano-octahedrons ({label})")
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(f"PdOcts_PFR_TOF_{label}.tiff", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    # TOF percent error vs time
    plt.figure()
    plt.scatter(
        t,
        err_TOF_pct,
        c=c,
        edgecolor="black",
        linewidth=0.5,
        s=50,
        alpha=0.8,
        label="|Error|")
    plt.ylim(bottom=0)
    plt.xlabel("Time (h)")
    plt.ylabel("Absolute error in TOF (%)")
    plt.title(rf"Pd/CeO$_2$ nano-octahedrons ({label})")
    plt.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(f"PdOcts_PFR_TOFerror_{label}.tiff", dpi=300, bbox_inches="tight")
    plt.show()
    plt.close()

    # Add to summary
    summary_lines.append(f"--- {label} (T={T:.1f} K) ---\n")
    summary_lines.append(f"RMSE_x = {rmse_x:.5f}\n")
    summary_lines.append(f"MAE_x  = {mae_x:.5f}\n")
    summary_lines.append(f"Mean abs TOF error (%) = {mean_err_TOF:.2f}\n\n")

TOF_all_exp = np.concatenate(TOF_all_exp)
TOF_all_pred = np.concatenate(TOF_all_pred)
t_all = np.concatenate(t_all)

# Parity plot all temperatures
model_label = "PdCeO2_nano-octahedrons_parity"

plt.figure()
norm = plt.Normalize(vmin=float(np.min(t_all)), vmax=float(np.max(t_all)))

scatter = plt.scatter(
    TOF_all_exp,
    TOF_all_pred,
    c=t_all,
    cmap="Greys",
    norm=norm,
    edgecolor="black",
    linewidth=0.5,
    s=50,
    alpha=0.8)

mn = float(min(TOF_all_exp.min(), TOF_all_pred.min()))
mx = float(max(TOF_all_exp.max(), TOF_all_pred.max()))

plt.plot([mn, mx], [mn, mx], "k--", label="Parity Line")

plt.xlabel("Experimental TOF (mol CH₄ oxidized / mol exposed Pd ⋅ s)")
plt.ylabel("Predicted TOF (mol CH₄ oxidized / mol exposed Pd ⋅ s)")
plt.title("Parity Plot Pd/CeO$_2$ nano-octahedrons")

x_ticks = np.linspace(mn, mx, 5)
y_ticks = np.linspace(mn, mx, 5)
plt.xticks(x_ticks)
plt.yticks(y_ticks)

cbar = plt.colorbar(scatter)
cbar.set_label("Time (h)")
tick_values = np.linspace(float(np.min(t_all)), float(np.max(t_all)), 5)
cbar.set_ticks(tick_values)
cbar.ax.set_yticklabels([f"{tick:.0f}" for tick in tick_values])

plt.legend(loc="upper left", bbox_to_anchor=(0, 1.0), frameon=False)
plt.tight_layout()
plt.savefig(
    f"PP_Temp_PdOcts_{model_label}.tiff",
    dpi=300,
    format="tiff",
    bbox_inches="tight"
)
plt.show()
plt.close()

# Save summary to text file
with open("PdOcts_PFR_deactivation_fit_summary_Mult.txt", "w") as f:
    f.writelines(summary_lines)

print("Saved summary to PdOcts_PFR_deactivation_fit_summary_Mult.txt")
end_time = time.time()

total_time = ((end_time - start_time)/60) # Time to run the code in minutes
print(f"\nTime to run the code = {total_time:.1f} minutes")
