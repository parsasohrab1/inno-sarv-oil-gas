# CatalystMind — گزارش بلوغ پژوهشی

ارزیابی داخلی و موقت؛ بدون گواهی TRL 5.

| ماژول | داده | ارزیابی موقت | مبنا |
|---|---|---:|---|
| twin | dme_berty_type, methanol_ml_curated, TheMeCat | TRL 3* | Berty-type laboratory surrogate |
| performance | methanol_ml_curated, TheMeCat, MSR-CSM, Ni-methanation | TRL 3* | grouped DOI holdout |
| deactivation | Ni-methanation, Pd-CeO2-TOS, MSR-CSM | TRL 2* | linear trend did not beat persistence baseline; no RUL |
| optimize | methanol_ml_curated, dme_berty_type, TheMeCat, wgs_chattoraj_2023_local | TRL 2* | surrogate is only moderately predictive; no prospective experiment or gain |
| rnd | methanol_ml_curated, TheMeCat | TRL 2* | retrospective ranking only; no prospective experiments |
| quality | methanol_ml_curated | TRL 2* | BET proxy; no factory QC labels |
| regen | regeneration_literature | TRL 2* | literature evidence only |
| plants | tep_monitoring, Ni-methanation, Pd-CeO2-TOS | TRL 2* | partial TEP subset with weak macro-F1; no SARV data |
| economics | catcost, regeneration_literature | TRL 2* | CatCost reference; no company cost inputs |

*TRL موقت پژوهشی، نه گواهی رسمی یا تأیید محیط صنعتی.*

## نتایج مدل‌ها

### performance

{
  "n_test": 213,
  "mae": 86.81358303507176,
  "rmse": 163.59323971595572,
  "r2": 0.5017389597803088,
  "spearman": 0.7014910453143902,
  "n_total": 1234,
  "n_train": 1021,
  "groups_total": 109,
  "groups_test": 24,
  "split": "group holdout by Reference DOI"
}

### quality

{
  "n_test": 213,
  "mae": 52.060478881447224,
  "rmse": 82.51596602910864,
  "r2": 0.20145930043324367,
  "spearman": 0.1311139627911494,
  "n_total": 1234,
  "n_train": 1021,
  "groups_total": 109,
  "groups_test": 24,
  "split": "group holdout by Reference DOI",
  "target": "BET m2/g",
  "scope": "BET proxy from composition/preparation descriptors; not full factory QC"
}

### rnd

{
  "rows_ranked": 30,
  "method": "retrospective published-row ranking",
  "prospective_validation": false
}

### optimization

{
  "base_model": "performance",
  "metrics": {
    "n_test": 213,
    "mae": 86.81358303507176,
    "rmse": 163.59323971595572,
    "r2": 0.5017389597803088,
    "spearman": 0.7014910453143902,
    "n_total": 1234,
    "n_train": 1021,
    "groups_total": 109,
    "groups_test": 24,
    "split": "group holdout by Reference DOI"
  },
  "method": "offline surrogate restricted to observed data support",
  "gain_claimed": false
}

### digital_twin

{
  "training_rows": 181,
  "test_rows": 40,
  "split": "stratified 78/22 by reaction system",
  "targets": {
    "x_CO2_product": {
      "n_test": 40,
      "mae": 0.0015622636021825876,
      "rmse": 0.002311769560027705,
      "r2": 0.9992876446091798,
      "spearman": 0.9901475429766744
    },
    "x_MeOH_product": {
      "n_test": 40,
      "mae": 0.0005558260373677264,
      "rmse": 0.000779470773804397,
      "r2": 0.9010782378366694,
      "spearman": 0.8252568454384294
    },
    "x_DME_product": {
      "n_test": 40,
      "mae": 0.00023883214880952391,
      "rmse": 0.00046735416042634545,
      "r2": 0.8918014271446528,
      "spearman": 0.9868195415834232
    }
  },
  "supplementary_audit": {
    "methanol_extended_temperature": {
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
    },
    "dme_extended_temperature": {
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
    },
    "tandem_configuration": {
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
    },
    "tandem_stirrer_speed": {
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
  },
  "limit": "small lab dataset; supplementary sweeps held aside; external reactor validation required"
}

### deactivation

{
  "series": 14,
  "test_points": 3943,
  "linear_mae_mean": 0.06660315121270041,
  "persistence_mae_mean": 0.018467712169707624,
  "series_better_than_persistence": 5,
  "split": "first 70% train, last 30% future holdout per series",
  "rul": "not estimated; no consistent run-to-failure endpoint",
  "status": "linear trend underperformed persistence baseline; no improved predictive deactivation model is accepted"
}

### plant_monitoring

{
  "rows": 27103,
  "features": 52,
  "classes": 14,
  "train": 18972,
  "test": 8131,
  "split": "chronological 70/30",
  "accuracy": 0.7020046734718977,
  "balanced_accuracy": 0.45334170509494925,
  "macro_f1": 0.2492856398397242,
  "note": "simulated Tennessee Eastman benchmark, not SARV plant data; this downloaded subset has 27,103 usable rows, not the 175,200 described in the README"
}

### regeneration

{
  "status": "literature evidence only",
  "paired_cycle_samples": 0,
  "ml_training": false,
  "reason": "no standardized fresh/spent/regenerated paired dataset"
}

### wgs_optimization

{
  "dataset": "wgs_chattoraj_2023_local",
  "selected_model": "extra_trees",
  "mae": 20.518438963721543,
  "rmse": 25.491248842621058,
  "r2": 0.35112053449592373,
  "spearman": 0.5822134943835203,
  "rows": 8397,
  "raw_rows": 8908,
  "features": 97,
  "study_groups": 82,
  "split": "5-fold GroupKFold grouped by Reference; no rows from a cited study cross train/test within a fold.",
  "benchmark": {
    "median_baseline": {
      "MAE": 28.581174390620664,
      "RMSE": 32.378647702810696,
      "R2": -0.046885581703321355,
      "Spearman": -0.18433418511832975
    },
    "random_forest": {
      "MAE": 20.922763305733593,
      "RMSE": 27.32234886113173,
      "R2": 0.2545511139220652,
      "Spearman": 0.5412674214622635
    },
    "extra_trees": {
      "MAE": 20.518438963721543,
      "RMSE": 25.491248842621058,
      "R2": 0.35112053449592373,
      "Spearman": 0.5822134943835203
    },
    "hist_gradient_boosting": {
      "MAE": 21.10790947630916,
      "RMSE": 27.83792842757133,
      "R2": 0.22615205536120253,
      "Spearman": 0.5453427227017104
    }
  },
  "license_warning": true,
  "industrial_validation": false,
  "note": "Research-only WGS benchmark; not transferable to methanol synthesis or Sarv plant without separate validation."
}

### economics

{
  "status": "CatCost 1.1.1 workbook structurally inspected; no SARV-specific cost prediction or recalculated outputs",
  "inputs": [
    "raw material prices",
    "batch size and synthesis route",
    "equipment CapEx",
    "labor and utilities",
    "yield/scrap",
    "regeneration/replacement",
    "downtime",
    "spent catalyst recovery/disposal"
  ],
  "financial_metrics_computed": false
}