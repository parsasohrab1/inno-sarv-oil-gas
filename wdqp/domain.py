"""ثابت‌های ساخت تجهیزات تحت فشار و پنجره حرارت ورودی.

پنجره‌ها دستورالعمل کیفی این سامانه برای شبیه‌ساز و بهینه‌سازند، نه تأیید
صلاحیت WPS طبق ASME IX یا ISO 15614.
"""

from __future__ import annotations

PROCESSES = ("SMAW", "GTAW", "GMAW", "FCAW", "SAW")
JOINTS = ("V-groove", "U-groove", "fillet")
POSITIONS = ("1G", "2G", "3G", "5G", "6G")
DEFECT_TYPES = (
    "crack",
    "porosity",
    "lack_of_fusion",
    "lack_of_penetration",
    "slag",
    "undercut",
)

TYPE_FA = {
    "sound": "سالم",
    "crack": "ترک",
    "porosity": "تخلخل",
    "lack_of_fusion": "عدم ذوب",
    "lack_of_penetration": "عدم نفوذ",
    "slag": "سرباره محبوس",
    "undercut": "بریدگی کناره",
}

PROCESS_FA = {
    "SMAW": "الکترود دستی",
    "GTAW": "آرگون تنگستن",
    "GMAW": "میگ",
    "FCAW": "سیم توپودری",
    "SAW": "زیرپودری",
}

MATERIALS = {
    "SA-516-70": {"ce": 0.43, "family": "cs", "preheat_c": 100, "pwht": False, "fa": "ورق کربنی مخزن"},
    "SA-106-B": {"ce": 0.40, "family": "cs", "preheat_c": 80, "pwht": False, "fa": "لوله کربنی"},
    "SA-335-P11": {"ce": 0.72, "family": "crmo", "preheat_c": 150, "pwht": True, "fa": "لوله کروم-مولیبدن"},
    "SA-387-11": {"ce": 0.70, "family": "crmo", "preheat_c": 150, "pwht": True, "fa": "ورق کروم-مولیبدن"},
    "SA-240-304": {"ce": 0.08, "family": "ss", "preheat_c": 0, "pwht": False, "fa": "زنگ‌نزن ۳۰۴"},
}

MATERIAL_NAMES = tuple(MATERIALS)

# جریان، ولتاژ و سرعت پیشرویِ دستورالعمل ثابت. حرارت ورودی از همین‌ها حساب می‌شود.
NOMINAL = {
    "SMAW": {"I": 130.0, "V": 25.0, "S": 120.0},
    "GTAW": {"I": 115.0, "V": 13.0, "S": 90.0},
    "GMAW": {"I": 210.0, "V": 25.0, "S": 320.0},
    "FCAW": {"I": 230.0, "V": 27.0, "S": 300.0},
    "SAW": {"I": 520.0, "V": 32.0, "S": 460.0},
}

GAS_SHIELD = frozenset({"GTAW", "GMAW", "FCAW"})
SLAG_PROCESS = frozenset({"SMAW", "FCAW", "SAW"})

EQUIPMENT = (
    {"tag": "V-101", "title": "مخزن تفکیک", "service": "گاز ترش", "design_pressure": 55.0, "lethal": True, "joint_category": "longitudinal"},
    {"tag": "V-102", "title": "مخزن میعانات", "service": "میعانات گازی", "design_pressure": 12.0, "lethal": False, "joint_category": "longitudinal"},
    {"tag": "E-201", "title": "مبدل پوسته و لوله", "service": "نفت خام", "design_pressure": 28.0, "lethal": False, "joint_category": "circumferential"},
    {"tag": "E-202", "title": "کولر هوایی", "service": "گاز شیرین", "design_pressure": 18.0, "lethal": False, "joint_category": "circumferential"},
    {"tag": "R-301", "title": "راکتور هیدروتریتینگ", "service": "هیدروژن و نفت", "design_pressure": 85.0, "lethal": True, "joint_category": "longitudinal"},
    {"tag": "C-401", "title": "برج تثبیت", "service": "گاز مایع", "design_pressure": 22.0, "lethal": False, "joint_category": "longitudinal"},
    {"tag": "P-501", "title": "اسپول خروجی کمپرسور", "service": "گاز صادراتی", "design_pressure": 64.0, "lethal": True, "joint_category": "circumferential"},
    {"tag": "P-502", "title": "هدر بخار", "service": "بخار فشار متوسط", "design_pressure": 16.0, "lethal": False, "joint_category": "circumferential"},
    {"tag": "D-601", "title": "درام بخار", "service": "بخار", "design_pressure": 40.0, "lethal": False, "joint_category": "longitudinal"},
    {"tag": "T-701", "title": "خط لوله انتقال", "service": "گاز طبیعی", "design_pressure": 70.0, "lethal": True, "joint_category": "circumferential"},
)

# جوشکاری که نقص عدم‌ذوب در موقعیت 6G برایش کاشته شده است.
PLANTED_WELDER = "W-07"
PLANTED_POSITION = "6G"
WELDER_IDS = tuple(f"W-{i:02d}" for i in range(1, 17))


def heat_input(voltage: float, current: float, speed_mm_min: float) -> float:
    """حرارت ورودی بر حسب کیلوژول بر میلی‌متر."""
    speed = max(float(speed_mm_min), 1.0)
    return float(voltage) * float(current) * 60.0 / (speed * 1000.0)


def hi_star(thickness: float) -> float:
    """حرارت ورودی هدف برای ضخامت داده شده، داخل همین شبیه‌ساز."""
    return 0.45 + 0.055 * float(thickness)


def hi_envelope(thickness: float) -> tuple[float, float]:
    star = hi_star(thickness)
    return 0.72 * star, 1.40 * star


def material_spec(name: str) -> dict:
    return MATERIALS[name]


def in_wps(row: dict) -> bool:
    """دستورالعمل ثابت فقط کمیت الکتریکی، پیش‌گرم و PWHT را می‌بیند.

    باد، رطوبت و جوشکار داخل این چک‌لیست نیستند. همین نقطه، اختلاف ماژول
    پیش‌بینی با بازرسی پس از انحراف از WPS است.
    """
    nom = NOMINAL[row["process"]]
    if abs(row["current"] - nom["I"]) / nom["I"] > 0.12:
        return False
    if abs(row["voltage"] - nom["V"]) / nom["V"] > 0.10:
        return False
    if abs(row["speed"] - nom["S"]) / nom["S"] > 0.15:
        return False
    spec = MATERIALS[row["material"]]
    if row["preheat"] + 15 < spec["preheat_c"]:
        return False
    if spec["pwht"] and not row["pwht"]:
        return False
    return True


def band_for(p_defect: float) -> str:
    if p_defect < 0.22:
        return "low"
    if p_defect < 0.45:
        return "watch"
    if p_defect < 0.70:
        return "high"
    return "critical"


BAND_FA = {
    "low": "پایین",
    "watch": "مراقبت",
    "high": "بالا",
    "critical": "بحرانی",
}


def consequence(row: dict) -> float:
    score = 1.0 + float(row["design_pressure"]) / 50.0
    if row["lethal"]:
        score += 1.6
    if row["joint_category"] == "longitudinal":
        score += 0.8
    return score


def ndt_method(row: dict, probs: dict) -> str:
    """روش آزمون پیشنهادی بر اساس نوع نقص محتمل و ضخامت."""
    crack = probs.get("crack", 0.0)
    undercut = probs.get("undercut", 0.0)
    volumetric = (
        probs.get("porosity", 0.0)
        + probs.get("lack_of_fusion", 0.0)
        + probs.get("lack_of_penetration", 0.0)
        + probs.get("slag", 0.0)
    )
    surface = "PT" if row["material"] == "SA-240-304" else "MT"
    volume = "UT" if row["thickness"] >= 25 else "RT"
    if crack >= 0.18 and crack >= volumetric / 2:
        return f"{surface} و {volume}"
    if undercut >= 0.15 and undercut > volumetric / 3:
        return f"VT و {surface}"
    return volume
