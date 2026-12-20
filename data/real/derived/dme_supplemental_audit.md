# DME/Berty-type supplemental audit

Main campaign: 181 rows; supplementary experiments: 50; total experiments: 231; equilibrium reference points: 27.

Supplementary sweeps were not mixed into model training; they are reserved for sensitivity and thermodynamic consistency checks.

## methanol_extended_temperature

{
  "rows": 7,
  "metrics": {
    "T_C": {
      "min": 178.46,
      "max": 279.18,
      "mean": 232.68714285714282
    },
    "X_CO2_pct": {
      "min": 0.374,
      "max": 12.301,
      "mean": 4.864571428571429
    },
    "Y_MeOH_pct": {
      "min": 0.374,
      "max": 1.537,
      "mean": 1.1581428571428571
    },
    "S_MeOH_pct": {
      "min": 9.061,
      "max": 99.965,
      "mean": 45.84342857142856
    }
  },
  "equilibrium_check": {
    "n": 7,
    "exceed_count": 0,
    "max_observed_minus_equilibrium_pct": -6.196000000000001,
    "mean_equilibrium_margin_pct": 10.824150000000001
  }
}

## dme_extended_temperature

{
  "rows": 7,
  "metrics": {
    "T_C": {
      "min": 199.86,
      "max": 281.21,
      "mean": 236.78
    },
    "X_MeOH_pct": {
      "min": 47.706,
      "max": 77.059,
      "mean": 64.31085714285713
    },
    "S_DME_pct": {
      "min": 29.071,
      "max": 88.691,
      "mean": 76.01585714285714
    },
    "Y_DME_pct": {
      "min": 22.402,
      "max": 63.046,
      "mean": 48.123285714285714
    }
  },
  "equilibrium_check": {
    "n": 7,
    "exceed_count": 0,
    "max_observed_minus_equilibrium_pct": -10.941000000000003,
    "mean_equilibrium_margin_pct": 25.858785714285712
  }
}

## tandem_configuration

{
  "rows": 15,
  "metrics": {
    "T_C": {
      "min": 226.74,
      "max": 275.26,
      "mean": 250.63600000000002
    },
    "X_CO2_pct": {
      "min": 4.032,
      "max": 13.648,
      "mean": 8.590866666666665
    },
    "Y_DME_pct": {
      "min": 0.466,
      "max": 1.068,
      "mean": 0.8580000000000001
    },
    "S_DME_pct": {
      "min": 3.097,
      "max": 10.657,
      "mean": 5.928066666666666
    }
  },
  "by_configuration": {
    "Granule Mix": {
      "X_CO2_pct": 9.2518,
      "Y_DME_pct": 0.9714,
      "S_DME_pct": 6.4968
    },
    "Powder Mix": {
      "X_CO2_pct": 8.3116,
      "Y_DME_pct": 0.7838,
      "S_DME_pct": 5.2416
    },
    "Two Beds": {
      "X_CO2_pct": 8.2092,
      "Y_DME_pct": 0.8188,
      "S_DME_pct": 6.0458
    }
  },
  "equilibrium_check": {
    "n": 15,
    "exceed_count": 0,
    "max_observed_minus_equilibrium_pct": -6.600800000000003,
    "mean_equilibrium_margin_pct": 9.402834
  }
}

## tandem_stirrer_speed

{
  "rows": 21,
  "metrics": {
    "Stirrer_Speed_RPM": {
      "min": 1200.0,
      "max": 4000.0,
      "mean": 2542.8571428571427
    },
    "X_CO2_pct": {
      "min": 4.841,
      "max": 6.195,
      "mean": 5.602857142857142
    },
    "Y_DME_pct": {
      "min": 0.561,
      "max": 1.002,
      "mean": 0.8222857142857142
    },
    "S_DME_pct": {
      "min": 5.554,
      "max": 10.564,
      "mean": 7.955666666666666
    }
  },
  "spearman_vs_speed": {
    "X_CO2_pct": {
      "rho": -0.07470825549071733,
      "pvalue": 0.7475718120420634
    },
    "Y_DME_pct": {
      "rho": 0.1848046320033534,
      "pvalue": 0.4225717155753087
    },
    "S_DME_pct": {
      "rho": 0.35388121021918734,
      "pvalue": 0.11553109957490869
    }
  },
  "by_speed": {
    "1200": {
      "X_CO2_pct": 5.4143,
      "Y_DME_pct": 0.7397,
      "S_DME_pct": 7.384
    },
    "1600": {
      "X_CO2_pct": 5.7237,
      "Y_DME_pct": 0.8,
      "S_DME_pct": 7.5583
    },
    "2000": {
      "X_CO2_pct": 5.714,
      "Y_DME_pct": 0.8287,
      "S_DME_pct": 7.9057
    },
    "2500": {
      "X_CO2_pct": 5.702,
      "Y_DME_pct": 0.85,
      "S_DME_pct": 8.0747
    },
    "3000": {
      "X_CO2_pct": 5.725,
      "Y_DME_pct": 0.8557,
      "S_DME_pct": 8.0637
    },
    "3500": {
      "X_CO2_pct": 5.5333,
      "Y_DME_pct": 0.8463,
      "S_DME_pct": 8.2987
    },
    "4000": {
      "X_CO2_pct": 5.4077,
      "Y_DME_pct": 0.8357,
      "S_DME_pct": 8.4047
    }
  }
}