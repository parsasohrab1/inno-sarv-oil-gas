"""کارگاه مرتبط شبیه‌سازی‌شده برای اعتبارسنجی TRL 5.

دادهٔ بایگانی شرکت سرو در این نسخه نیست. کارگاه، سازوکارهای شناخته‌شدهٔ نقص جوش
را با نویز کم می‌سازد:

- حرارت ورودیِ دستورالعمل ثابت برای ضخامت نامتناسب، عدم ذوب یا بریدگی می‌دهد
- باد روی فرآیند گازمحافظ، تخلخل می‌دهد حتی اگر جریان و ولتاژ داخل WPS باشد
- حذف پیش‌گرم یا PWHT روی فولاد کربنی و کروم-مولیبدن، ترک می‌دهد
- جوشکار W-07 در موقعیت 6G عدم ذوب تکراری دارد، با پارامتر الکتریکی سالم

کارگاه ارزیابی همان دستورالعمل را در هفته‌ای بادگیرتر اجرا می‌کند.
"""

from __future__ import annotations

import numpy as np

from wdqp.domain import (
    EQUIPMENT,
    GAS_SHIELD,
    MATERIALS,
    NOMINAL,
    PLANTED_POSITION,
    PLANTED_WELDER,
    SLAG_PROCESS,
    WELDER_IDS,
    heat_input,
    hi_star,
    in_wps,
)

N_CAMPAIGNS = 12
TEST_FROM = 8
SEAMS_PER = 64


def _sigmoid(z: float) -> float:
    z = float(np.clip(z, -12, 12))
    return 1.0 / (1.0 + np.exp(-z))


def _welders(rng: np.random.Generator) -> list[dict]:
    people = []
    for code in WELDER_IDS:
        if code == PLANTED_WELDER:
            skill = 0.78
        else:
            skill = float(np.clip(rng.normal(0.80, 0.06), 0.64, 0.95))
        people.append({"id": code, "skill": skill, "name": f"جوشکار {code}"})
    return people


def _pick_process(rng: np.random.Generator, family: str, thickness_hint: float) -> str:
    if family == "ss":
        return str(rng.choice(["GTAW", "GMAW"], p=[0.55, 0.45]))
    if thickness_hint >= 30:
        return str(rng.choice(["SAW", "FCAW", "SMAW"], p=[0.55, 0.30, 0.15]))
    return str(rng.choice(["SMAW", "GTAW", "GMAW", "FCAW", "SAW"], p=[0.28, 0.18, 0.24, 0.18, 0.12]))


def _pick_material(rng: np.random.Generator) -> str:
    return str(rng.choice(list(MATERIALS), p=[0.30, 0.22, 0.16, 0.14, 0.18]))


def _kind(rng: np.random.Generator, test: bool, process: str) -> str:
    gas = process in GAS_SHIELD
    if test:
        weights = {
            "weather": 0.22 if gas else 0.0,
            "matched": 0.64,
            "mismatch": 0.05,
            "discipline": 0.05,
            "electrical": 0.04,
        }
    else:
        weights = {
            "weather": 0.18 if gas else 0.0,
            "matched": 0.46,
            "mismatch": 0.14,
            "discipline": 0.12,
            "electrical": 0.10,
        }
    names = list(weights)
    probs = np.asarray(list(weights.values()), dtype=float)
    probs = probs / probs.sum()
    return str(rng.choice(names, p=probs))


def _thickness_for(rng: np.random.Generator, process: str, kind: str) -> float:
    nom = NOMINAL[process]
    nominal_hi = heat_input(nom["V"], nom["I"], nom["S"])
    t_match = max(6.0, (nominal_hi - 0.45) / 0.055)
    if kind == "mismatch":
        scale = float(rng.uniform(1.75, 2.20) if rng.random() < 0.7 else rng.uniform(0.38, 0.55))
        thickness = t_match * scale
    else:
        thickness = t_match * float(rng.uniform(0.93, 1.07))
    return round(float(np.clip(thickness, 6.0, 50.0)), 1)


def defect_logits(row: dict) -> dict[str, float]:
    """امتیاز پنهان انواع نقص. فقط مولد داده این تابع را صدا می‌زند."""
    spec = MATERIALS[row["material"]]
    nom = NOMINAL[row["process"]]
    ratio = row["heat_input"] / hi_star(row["thickness"])
    low_hi = 1.0 if ratio < 0.80 else 0.0
    high_hi = 1.0 if ratio > 1.50 else 0.0
    shield = 1.0 if row["process"] in GAS_SHIELD and row["wind"] >= 2.0 else 0.0
    preheat_bad = 1.0 if spec["preheat_c"] and row["preheat"] + 15 < spec["preheat_c"] else 0.0
    pwht_bad = 1.0 if spec["pwht"] and not row["pwht"] else 0.0
    damp_electrode = 1.0 if row["process"] == "SMAW" and (not row["low_hydrogen"]) and row["humidity"] >= 75 else 0.0
    fast = 1.0 if row["speed"] > nom["S"] * 1.25 and row["process"] in SLAG_PROCESS else 0.0
    planted = 1.0 if row["welder_id"] == PLANTED_WELDER and row["position"] == PLANTED_POSITION else 0.0

    return {
        "crack": -5.2 + 7.5 * max(preheat_bad, pwht_bad),
        "porosity": -5.2 + 7.5 * shield + 7.3 * damp_electrode,
        "lack_of_fusion": -5.2 + 7.5 * low_hi + 7.4 * planted,
        "lack_of_penetration": -5.3 + 7.2 * low_hi,
        "slag": -5.4 + 6.8 * fast,
        "undercut": -5.2 + 7.4 * high_hi,
    }


def _sample_params(rng: np.random.Generator, process: str, spec: dict, kind: str) -> dict:
    nom = NOMINAL[process]
    if kind == "electrical":
        if rng.random() < 0.5:
            current = nom["I"] * float(rng.uniform(0.55, 0.72))
            speed = nom["S"] * float(rng.uniform(1.35, 1.65))
        else:
            current = nom["I"] * float(rng.uniform(1.28, 1.48))
            speed = nom["S"] * float(rng.uniform(0.55, 0.72))
        voltage = nom["V"] * float(rng.normal(1.0, 0.03))
        preheat = spec["preheat_c"] + float(rng.uniform(10, 35))
        pwht = bool(spec["pwht"])
        low_h = True
        humidity = float(rng.uniform(34, 58))
        wind = float(rng.uniform(0.2, 1.2))
    elif kind == "discipline":
        current = nom["I"] * float(rng.normal(1.0, 0.025))
        voltage = nom["V"] * float(rng.normal(1.0, 0.02))
        speed = nom["S"] * float(rng.normal(1.0, 0.03))
        preheat = float(rng.uniform(15, 35))
        pwht = False
        low_h = bool(rng.random() < 0.15)
        humidity = float(rng.uniform(78, 94))
        wind = float(rng.uniform(0.2, 1.3))
    elif kind == "weather":
        current = nom["I"] * float(rng.normal(1.0, 0.025))
        voltage = nom["V"] * float(rng.normal(1.0, 0.02))
        speed = nom["S"] * float(rng.normal(1.0, 0.03))
        preheat = spec["preheat_c"] + float(rng.uniform(12, 40))
        pwht = bool(spec["pwht"])
        low_h = True
        humidity = float(rng.uniform(36, 62))
        wind = float(rng.uniform(2.8, 5.4))
    else:
        current = nom["I"] * float(rng.normal(1.0, 0.025))
        voltage = nom["V"] * float(rng.normal(1.0, 0.02))
        speed = nom["S"] * float(rng.normal(1.0, 0.03))
        preheat = spec["preheat_c"] + float(rng.uniform(12, 40))
        pwht = bool(spec["pwht"])
        low_h = True
        humidity = float(rng.uniform(34, 60))
        wind = float(rng.uniform(0.1, 1.15))

    current = float(np.clip(current, 70, 860))
    voltage = float(np.clip(voltage, 10, 38))
    speed = float(np.clip(speed, 45, 820))
    preheat = float(np.clip(preheat, 15, 260))
    return {
        "current": current,
        "voltage": voltage,
        "speed": speed,
        "heat_input": heat_input(voltage, current, speed),
        "preheat": preheat,
        "interpass": float(np.clip(preheat + rng.uniform(15, 55), 20, 320)),
        "humidity": float(np.clip(humidity, 20, 98)),
        "wind": float(np.clip(wind, 0, 8)),
        "low_hydrogen": bool(low_h),
        "pwht": bool(pwht),
    }


def generate(seed: int = 14) -> list[dict]:
    rng = np.random.default_rng(seed)
    welders = _welders(rng)
    by_id = {person["id"]: person for person in welders}
    history = {person["id"]: [0, 0] for person in welders}
    records: list[dict] = []

    for campaign in range(N_CAMPAIGNS):
        test = campaign >= TEST_FROM
        for index in range(SEAMS_PER):
            material = _pick_material(rng)
            spec = MATERIALS[material]
            process = _pick_process(rng, spec["family"], float(rng.uniform(8, 36)))
            if rng.random() < 0.16:
                position = "6G"
            else:
                position = str(rng.choice(["1G", "2G", "3G", "5G"], p=[0.42, 0.22, 0.20, 0.16]))
            if position == PLANTED_POSITION and rng.random() < 0.48:
                welder = by_id[PLANTED_WELDER]
            else:
                welder = welders[int(rng.integers(0, len(welders)))]
            joint = str(rng.choice(["V-groove", "U-groove", "fillet"], p=[0.62, 0.18, 0.20]))
            equipment = EQUIPMENT[int(rng.integers(0, len(EQUIPMENT)))]
            ambient = float(rng.uniform(18, 41) if test else rng.uniform(12, 40))
            kind = _kind(rng, test, process)
            thickness = _thickness_for(rng, process, kind)
            seam_id = f"S-{campaign:02d}-{index:03d}"

            for pass_index in range(2):
                params = _sample_params(rng, process, spec, kind)
                prior_n = history[welder["id"]][1]
                prior = history[welder["id"]][0] / prior_n if prior_n else (1.0 - welder["skill"]) * 0.05
                row = {
                    "pass_id": f"{seam_id}-P{pass_index + 1}",
                    "seam_id": seam_id,
                    "campaign": campaign,
                    "is_test": test,
                    "equipment_tag": equipment["tag"],
                    "equipment_title": equipment["title"],
                    "service": equipment["service"],
                    "design_pressure": equipment["design_pressure"],
                    "lethal": equipment["lethal"],
                    "joint_category": equipment["joint_category"],
                    "process": process,
                    "material": material,
                    "joint": joint,
                    "position": position,
                    "thickness": thickness,
                    "welder_id": welder["id"],
                    "welder_skill": welder["skill"],
                    "prior_defect_rate": float(prior),
                    "ambient": ambient,
                    "carbon_eq": spec["ce"],
                    "kind": kind,
                    **params,
                }
                row["in_wps"] = in_wps(row)
                logits = defect_logits(row)
                flags = []
                for name, base in logits.items():
                    noisy = base + float(rng.normal(0.0, 0.05))
                    if rng.random() < _sigmoid(noisy):
                        flags.append((name, base))
                if flags:
                    row["defect"] = True
                    row["defect_type"] = max(flags, key=lambda item: item[1])[0]
                else:
                    row["defect"] = False
                    row["defect_type"] = "sound"
                history[welder["id"]][1] += 1
                history[welder["id"]][0] += int(row["defect"])
                records.append(row)
    return records
