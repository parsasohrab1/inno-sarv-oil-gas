"""آستانه‌های از پیش ثبت‌شده برای شبیه‌سازی اولیه عملکرد.

این آستانه‌ها قبل از دیدن نتیجهٔ اجرا ثابت شده‌اند. اگر اجرایی به آن‌ها نرسد،
آستانه پایین آورده نمی‌شود؛ مکانیسم شبیه‌ساز یا مدل اصلاح می‌شود.
"""

INSPECTION_BUDGET = 0.30
ALERT_P = 0.50
ACTIVITY_FAIL = 0.75

# mode: ge | le | bool
GATES = {
    "activity_r2": ("ge", 0.80),
    "activity_mae": ("le", 0.06),
    "selectivity_r2_meoh": ("ge", 0.70),
    "spec_auroc": ("ge", 0.80),
    "spec_recall_at_30": ("ge", 0.65),
    "deact_auroc": ("ge", 0.80),
    "rul_spearman": ("ge", 0.75),
    "optimizer_gain": ("ge", 0.08),
    "optimizer_in_envelope": ("ge", 1.0),
    "rd_spearman": ("ge", 0.75),
    "rd_fail_recall_bottom30": ("ge", 0.65),
    "regen_agreement": ("ge", 0.75),
    "monitor_recall": ("ge", 0.70),
    "monitor_precision": ("ge", 0.60),
    "rca_supplier_hit": ("bool", True),
}


def gate_passed(key, value):
    mode, limit = GATES[key]
    if mode == "bool":
        return bool(value) is bool(limit)
    if mode == "ge":
        return float(value) >= float(limit)
    if mode == "le":
        return float(value) <= float(limit)
    raise KeyError(mode)
