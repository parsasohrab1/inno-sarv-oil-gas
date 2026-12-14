"""ثابت‌های فیزیکی و اقتصادی نمونه اولیه CatalystMind.

پنجره دما، فشار و نسبت خوراک قاعدهٔ داخلی همین شبیه‌ساز است، نه دستورالعمل
بهره‌برداری مجوزدهنده و نه مشخصات اختصاصی شرکت سرو.
"""

FAMILIES_ORDER = ["H2-SR", "NH3-SR", "MEOH", "HDS", "DRI"]
SUPPLIERS = [f"S-{i:02d}" for i in range(1, 9)]
PLANTED_SUPPLIER = "S-07"
SNAPSHOTS = (30, 90, 120, 180, 360)
DECISION_TOS = 120

FAMILIES = {
    "H2-SR": {
        "fa": "ریفرمینگ بخار هیدروژن",
        "domain": "هیدروژن",
        "metal_name": "نیکل",
        "metal": 15.0, "metal_min": 13.2, "metal_max": 16.8,
        "bet": 20.0, "bet_min": 14.0, "bet_max": 32.0,
        "crush_min": 90.0, "crush_max": 220.0,
        "moisture_max": 1.2,
        "d50_min": 3.5, "d50_max": 6.5,
        "pore_min": 0.22, "pore_max": 0.48,
        "t_nom": 780.0, "p_nom": 22.0, "ratio_nom": 3.0,
        "ratio_fa": "بخار به کربن",
        "calc_nom": 520.0,
        "poison": "sulfur",
        "coke": True,
    },
    "NH3-SR": {
        "fa": "ریفرمینگ اولیه آمونیاک",
        "domain": "آمونیاک",
        "metal_name": "نیکل",
        "metal": 16.0, "metal_min": 14.0, "metal_max": 18.0,
        "bet": 18.0, "bet_min": 12.0, "bet_max": 28.0,
        "crush_min": 100.0, "crush_max": 240.0,
        "moisture_max": 1.1,
        "d50_min": 4.0, "d50_max": 7.0,
        "pore_min": 0.18, "pore_max": 0.42,
        "t_nom": 760.0, "p_nom": 30.0, "ratio_nom": 3.3,
        "ratio_fa": "بخار به کربن",
        "calc_nom": 540.0,
        "poison": "sulfur",
        "coke": True,
    },
    "MEOH": {
        "fa": "سنتز متانول",
        "domain": "متانول",
        "metal_name": "مس",
        "metal": 48.0, "metal_min": 42.0, "metal_max": 54.0,
        "bet": 90.0, "bet_min": 70.0, "bet_max": 130.0,
        "crush_min": 70.0, "crush_max": 180.0,
        "moisture_max": 1.0,
        "d50_min": 3.0, "d50_max": 5.5,
        "pore_min": 0.15, "pore_max": 0.35,
        "t_nom": 250.0, "p_nom": 75.0, "ratio_nom": 2.1,
        "ratio_fa": "هیدروژن به اکسید کربن",
        "calc_nom": 360.0,
        "poison": "sulfur",
        "coke": False,
    },
    "HDS": {
        "fa": "هیدرودسولفوریزاسیون",
        "domain": "پالایش",
        "metal_name": "کبالت-مولیبدن",
        "metal": 14.0, "metal_min": 12.0, "metal_max": 16.5,
        "bet": 210.0, "bet_min": 160.0, "bet_max": 280.0,
        "crush_min": 60.0, "crush_max": 160.0,
        "moisture_max": 1.4,
        "d50_min": 1.2, "d50_max": 2.8,
        "pore_min": 0.40, "pore_max": 0.70,
        "t_nom": 340.0, "p_nom": 55.0, "ratio_nom": 4.0,
        "ratio_fa": "هیدروژن به خوراک",
        "calc_nom": 480.0,
        "poison": "metals",
        "coke": False,
    },
    "DRI": {
        "fa": "ریفرمینگ احیای مستقیم",
        "domain": "فولاد",
        "metal_name": "نیکل",
        "metal": 12.0, "metal_min": 10.2, "metal_max": 13.8,
        "bet": 16.0, "bet_min": 10.0, "bet_max": 24.0,
        "crush_min": 110.0, "crush_max": 260.0,
        "moisture_max": 1.0,
        "d50_min": 6.0, "d50_max": 12.0,
        "pore_min": 0.16, "pore_max": 0.36,
        "t_nom": 820.0, "p_nom": 8.0, "ratio_nom": 1.6,
        "ratio_fa": "بخار به کربن",
        "calc_nom": 560.0,
        "poison": "sulfur",
        "coke": True,
    },
}

PLANTS = [
    ("U-H2-01", "واحد هیدروژن ۱", "H2-SR"),
    ("U-H2-02", "واحد هیدروژن ۲", "H2-SR"),
    ("U-NH3-01", "واحد آمونیاک", "NH3-SR"),
    ("U-MEOH-01", "واحد متانول ۱", "MEOH"),
    ("U-MEOH-02", "واحد متانول ۲", "MEOH"),
    ("U-HDS-01", "واحد تصفیه هیدروژنی ۱", "HDS"),
    ("U-HDS-02", "واحد تصفیه هیدروژنی ۲", "HDS"),
    ("U-DRI-01", "واحد احیای مستقیم", "DRI"),
]

MODULES = [
    {"id": "twin", "index": "۱", "title": "دوقلوی دیجیتال کاتالیست", "text": "ارتباط ویژگی ساخت، شرایط بهره‌برداری و عملکرد را برای سناریوهای مختلف شبیه می‌کند."},
    {"id": "performance", "index": "۲", "title": "پیش‌بینی عملکرد", "text": "فعالیت، انتخاب‌پذیری و بازده را از داده‌های آزمایشگاهی و شرایط واحد برآورد می‌کند."},
    {"id": "deactivation", "index": "۳", "title": "پیش‌بینی غیرفعال‌شدن", "text": "روند افت فعالیت، عوامل مؤثر و عمر باقی‌مانده را رتبه می‌کند."},
    {"id": "optimize", "index": "۴", "title": "بهینه‌سازی شرایط عملیاتی", "text": "محدودهٔ دما، فشار و نسبت خوراک را برای توازن بازده، انرژی و پایداری پیشنهاد می‌دهد."},
    {"id": "rnd", "index": "۵", "title": "هوشمندسازی تحقیق و توسعه", "text": "فرمولاسیون‌ها را برای آزمون بعدی اولویت می‌دهد. تصمیم نهایی با کارشناس و آزمون تخصصی است."},
    {"id": "quality", "index": "۶", "title": "کنترل کیفیت تولید", "text": "احتمال انحراف سطح ویژه، فلز فعال، استحکام و رطوبت را از مواد و شرایط ساخت می‌سنجد."},
    {"id": "regen", "index": "۷", "title": "احیا و جایگزینی", "text": "ادامه، احیا یا تعویض را با روند فعالیت و هزینهٔ نسبی مقایسه می‌کند."},
    {"id": "plants", "index": "۸", "title": "پایش واحد مشتری", "text": "فاصلهٔ عملکرد صنعتی از آزمون آزمایشگاهی را برای واحدهای منتخب نشان می‌دهد."},
    {"id": "economics", "index": "۹", "title": "هوشمندی فنی و اقتصادی", "text": "هزینهٔ چرخه عمر، ارزش فعالیت و صرفه‌جویی نسبی بهینه‌سازی را کنار هم می‌گذارد."},
]

FAIL_FA = {
    "metal": "فلز فعال",
    "bet": "سطح ویژه",
    "crush": "استحکام",
    "moisture": "رطوبت",
    "d50": "اندازه ذره",
    "pore": "حجم تخلخل",
}

ACTION_FA = {
    "continue": "ادامه بهره‌برداری",
    "regen": "احیا",
    "replace": "جایگزینی",
}

VALUE = 8.0
TARGET = 0.90
HORIZON = 180
REGEN_CAPEX = 95.0
REPLACE_CAPEX = 150.0
REGEN_DOWN_DAYS = 16
REPLACE_DOWN_DAYS = 28
REPLACE_FRESH = 0.91
REPLACE_K = 0.00015


def family_of(key):
    return FAMILIES[key]


def plants_for(family):
    return [item for item in PLANTS if item[2] == family]


def decay_k(family, poison, metals, t_rel, ratio_rel):
    """نرخ افت روزانه. آستانه‌ها تیز هستند تا عامل غالب از نویز جدا بماند."""
    spec = FAMILIES[family]
    k = 0.00012
    if spec["poison"] == "sulfur" and poison >= 2.0:
        k += 0.0009 * poison
    if spec["poison"] == "metals" and metals >= 3.0:
        k += 0.00075 * metals
    if spec["coke"] and ratio_rel < 0.90:
        k += 0.018 * (0.92 - ratio_rel)
    if t_rel > 1.06:
        k += 0.045 * (t_rel - 1.06)
    return k


def activity_at(fresh, family, t_rel, p_rel, ratio_rel, poison, metals, tos):
    spec = FAMILIES[family]
    thermal = 1.0
    if family == "MEOH":
        thermal -= 1.8 * max(0.0, 0.97 - t_rel)
        thermal -= 1.1 * max(0.0, t_rel - 1.05)
    else:
        thermal -= 1.3 * max(0.0, 0.96 - t_rel)
        thermal -= 0.25 * max(0.0, t_rel - 1.05)
    pressure = 1.0 - 0.40 * max(0.0, 0.94 - p_rel)
    feed = 1.0
    if spec["coke"] and ratio_rel < 0.90:
        feed -= 0.55 * (0.90 - ratio_rel)
    if family == "MEOH" and ratio_rel < 0.90:
        feed -= 0.40 * (0.90 - ratio_rel)
    thermal = min(1.05, max(0.35, thermal))
    pressure = min(1.02, max(0.60, pressure))
    feed = min(1.02, max(0.45, feed))
    k = decay_k(family, poison, metals, t_rel, ratio_rel)
    aging = max(0.08, 1.0 - k * tos)
    activity = min(0.99, max(0.04, fresh * thermal * pressure * feed * aging))
    return activity, k


def selectivity_of(family, t_rel, ratio_rel):
    spec = FAMILIES[family]
    sel = 0.94 if family == "MEOH" else 0.96
    if family == "MEOH" and t_rel > 1.055:
        sel = 0.58
    elif family == "MEOH" and ratio_rel < 0.90:
        sel = 0.76
    elif spec["coke"] and ratio_rel < 0.85:
        sel = 0.83
    return sel


def in_envelope(t_rel, p_rel, ratio_rel):
    return 0.97 <= t_rel <= 1.04 and 0.95 <= p_rel <= 1.06 and 0.98 <= ratio_rel <= 1.20


def off_window(t_rel, ratio_rel):
    return t_rel > 1.06 or t_rel < 0.97 or ratio_rel < 0.90


def spec_flags(family, metal, bet, crush, moisture, d50, pore):
    spec = FAMILIES[family]
    flags = []
    if not spec["metal_min"] <= metal <= spec["metal_max"]:
        flags.append("metal")
    if not spec["bet_min"] <= bet <= spec["bet_max"]:
        flags.append("bet")
    if not spec["crush_min"] <= crush <= spec["crush_max"]:
        flags.append("crush")
    if moisture > spec["moisture_max"]:
        flags.append("moisture")
    if not spec["d50_min"] <= d50 <= spec["d50_max"]:
        flags.append("d50")
    if not spec["pore_min"] <= pore <= spec["pore_max"]:
        flags.append("pore")
    return flags


def remaining_life(k, tos):
    total = 0.25 / max(k, 1e-6)
    return float(min(720.0, max(15.0, total - tos)))


def _aging_activity(fresh, k, tos, day):
    aging = max(0.08, 1.0 - k * (tos + day))
    return min(0.99, max(0.04, fresh * aging))


def integral_loss(fresh, k, tos, start_day, end_day):
    loss = 0.0
    for day in range(int(start_day), int(end_day)):
        activity = _aging_activity(fresh, k, tos, day)
        loss += max(0.0, TARGET - activity) * VALUE
    return loss


def scenario_cost(action, fresh, k, reversible, tos=DECISION_TOS):
    """هزینهٔ نسبی افق ۱۸۰ روزه. واحد، شاخص شبیه‌سازی است نه ریال."""
    if action == "continue":
        return integral_loss(fresh, k, tos, 0, HORIZON)
    if action == "regen":
        if reversible:
            fresh2, k2, tos2 = fresh * 0.94, 0.00015, 0.0
        else:
            fresh2, k2, tos2 = fresh * 0.50, k, 0.0
        down = REGEN_DOWN_DAYS * TARGET * VALUE
        run = max(0, HORIZON - REGEN_DOWN_DAYS)
        return REGEN_CAPEX + down + integral_loss(fresh2, k2, tos2, 0, run)
    if action == "replace":
        down = REPLACE_DOWN_DAYS * TARGET * VALUE
        run = max(0, HORIZON - REPLACE_DOWN_DAYS)
        return REPLACE_CAPEX + down + integral_loss(REPLACE_FRESH, REPLACE_K, 0.0, 0, run)
    raise KeyError(action)


def best_action(fresh, k, reversible, tos=DECISION_TOS):
    costs = {name: scenario_cost(name, fresh, k, reversible, tos) for name in ACTION_FA}
    action = min(costs, key=costs.get)
    return action, costs


def objective(activity, selectivity, activity_later, t_rel, p_rel):
    energy = 0.35 * max(0.0, t_rel - 1.0) + 0.08 * max(0.0, p_rel - 1.0)
    stability = 0.50 * max(0.0, activity - activity_later)
    return activity * selectivity - energy - stability


def rel_of(family, temperature, pressure, ratio):
    spec = FAMILIES[family]
    return temperature / spec["t_nom"], pressure / spec["p_nom"], ratio / spec["ratio_nom"]


def absolute_of(family, t_rel, p_rel, ratio_rel):
    spec = FAMILIES[family]
    return t_rel * spec["t_nom"], p_rel * spec["p_nom"], ratio_rel * spec["ratio_nom"]
