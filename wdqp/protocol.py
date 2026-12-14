"""آستانه‌های از پیش ثبت‌شده برای اعتبارسنجی TRL 5.

این عددها قبل از دیدن خروجی اجرا نوشته شده‌اند. گزارش حق ندارد برای پاس شدن،
آستانه را جابه‌جا کند. اگر اجرا نرسد، مدل یا سناریو اصلاح می‌شود.
"""

# بودجه آزمون: سهم درزهایی که در برنامه بازرسی می‌آیند
INSPECTION_BUDGET = 0.40

# باند هشدار برای شمارش برخورد / هشدار نادرست روی درز
ALARM_P = 0.45

THRESHOLDS = {
    "auroc_test": 0.80,
    "auroc_in_wps": 0.72,
    "auroc_wps_baseline_in_wps": 0.62,
    "wind_ablation_gap": 0.05,
    "recall_at_30": 0.65,
    "optimizer_reduction": 0.08,
    "optimizer_in_envelope": 1.0,
    "inspection_recall": 0.60,
    "inspection_weighted": 0.72,
}

GATES = (
    ("auroc_test", "ge"),
    ("auroc_in_wps", "ge"),
    ("auroc_wps_baseline_in_wps", "le"),
    ("wind_ablation_gap", "ge"),
    ("recall_at_30", "ge"),
    ("optimizer_reduction", "ge"),
    ("optimizer_in_envelope", "ge"),
    ("inspection_recall", "ge"),
    ("inspection_weighted", "ge"),
    ("rca_hit", "bool"),
)


def gate_passed(key: str, value, mode: str) -> bool:
    if mode == "bool":
        return bool(value)
    bar = THRESHOLDS[key]
    if mode == "ge":
        return float(value) >= bar
    if mode == "le":
        return float(value) <= bar
    raise KeyError(mode)
