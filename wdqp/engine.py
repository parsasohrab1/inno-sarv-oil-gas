"""چهار ماژول WDQP روی یک مدل و قواعد عملیاتی مشترک.

۱. پیش‌بینی احتمال نقص هر پاس
۲. بهینه‌سازی پارامتر داخل پنجره حرارت ورودی
۳. رتبه‌بندی علل تکرار نقص با دادهٔ آزمون غیرمخرب
۴. اولویت‌بندی آزمون با احتمال × پیامد
"""

from __future__ import annotations

import os
from collections import defaultdict

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "8")

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

from wdqp.domain import (
    BAND_FA,
    DEFECT_TYPES,
    GAS_SHIELD,
    JOINTS,
    MATERIAL_NAMES,
    MATERIALS,
    NOMINAL,
    PLANTED_POSITION,
    PLANTED_WELDER,
    POSITIONS,
    PROCESSES,
    TYPE_FA,
    WELDER_IDS,
    band_for,
    consequence,
    heat_input,
    hi_envelope,
    hi_star,
    in_wps,
    ndt_method,
)
from wdqp.protocol import ALARM_P, GATES, INSPECTION_BUDGET, THRESHOLDS, gate_passed

FEATURE_DROP_WIND = "wind"


def feature_vector(row: dict, drop: str | None = None) -> list[float]:
    star = hi_star(row["thickness"])
    ratio = row["heat_input"] / star
    wind = 0.0 if drop == FEATURE_DROP_WIND else float(row["wind"])
    shield_wind = wind if row["process"] in GAS_SHIELD else 0.0
    preheat_shortfall = max(0.0, MATERIALS[row["material"]]["preheat_c"] - float(row["preheat"]))
    values = [
        float(row["thickness"]),
        float(row["current"]),
        float(row["voltage"]),
        float(row["speed"]),
        float(row["heat_input"]),
        float(ratio),
        float(row["preheat"]),
        float(row["interpass"]),
        float(row["ambient"]),
        float(row["humidity"]),
        wind,
        float(row["welder_skill"]),
        float(row["prior_defect_rate"]),
        float(row["carbon_eq"]),
        1.0 if row["low_hydrogen"] else 0.0,
        1.0 if row["pwht"] else 0.0,
        float(ratio - 1.0),
        float(shield_wind),
        float(preheat_shortfall),
    ]
    for name in PROCESSES:
        values.append(1.0 if row["process"] == name else 0.0)
    for name in MATERIAL_NAMES:
        values.append(1.0 if row["material"] == name else 0.0)
    for name in JOINTS:
        values.append(1.0 if row["joint"] == name else 0.0)
    for name in POSITIONS:
        values.append(1.0 if row["position"] == name else 0.0)
    welder_id = row.get("welder_id")
    for name in WELDER_IDS:
        values.append(1.0 if welder_id == name else 0.0)
    return values


def _matrix(records: list[dict], drop: str | None = None) -> np.ndarray:
    return np.asarray([feature_vector(r, drop=drop) for r in records], dtype=np.float64)


class WeldModel:
    """احتمال نقص دودویی، به‌علاوهٔ سهم هر نوع نقص وقتی نقص رخ داده باشد."""

    def __init__(self, binary: HistGradientBoostingClassifier, typer: HistGradientBoostingClassifier):
        self.binary = binary
        self.typer = typer


def _booster() -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(
        max_depth=5,
        learning_rate=0.07,
        max_iter=220,
        min_samples_leaf=12,
        random_state=14,
    )


def fit_model(records: list[dict], drop: str | None = None) -> WeldModel:
    train = [r for r in records if not r["is_test"]]
    binary = _booster()
    binary.fit(_matrix(train, drop=drop), np.asarray([1 if r["defect"] else 0 for r in train]))
    defective = [r for r in train if r["defect"]]
    typer = _booster()
    typer.fit(_matrix(defective, drop=drop), np.asarray([r["defect_type"] for r in defective]))
    return WeldModel(binary, typer)


def _proba_row(model, row: dict, drop: str | None = None) -> dict[str, float]:
    return predict_many(model, [row], drop=drop)[0]


def predict_many(model, records: list[dict], drop: str | None = None) -> list[dict[str, float]]:
    if not records:
        return []
    matrix = _matrix(records, drop=drop)
    defect_p = model.binary.predict_proba(matrix)[:, list(model.binary.classes_).index(1)]
    type_proba = model.typer.predict_proba(matrix)
    type_names = [str(c) for c in model.typer.classes_]
    out = []
    for p_def, row_p in zip(defect_p, type_proba):
        raw = {name: float(p) for name, p in zip(type_names, row_p)}
        total = sum(raw.values()) or 1.0
        dist = {name: 0.0 for name in DEFECT_TYPES}
        for name, p in raw.items():
            if name in dist:
                dist[name] = float(p_def) * p / total
        dist["sound"] = float(1.0 - p_def)
        out.append(dist)
    return out


def attach_predictions(model, records: list[dict]) -> None:
    dists = predict_many(model, records)
    for row, dist in zip(records, dists):
        row["probs"] = dist
        row["p_defect"] = float(1.0 - dist.get("sound", 0.0))
        row["band"] = band_for(row["p_defect"])


def wps_baseline_score(row: dict) -> float:
    """امتیاز چک‌لیست دستورالعمل ثابت. باد و رطوبت و جوشکار را نمی‌بیند."""
    nom = NOMINAL[row["process"]]
    score = abs(row["current"] - nom["I"]) / nom["I"]
    score += abs(row["voltage"] - nom["V"]) / nom["V"]
    score += abs(row["speed"] - nom["S"]) / nom["S"]
    spec = MATERIALS[row["material"]]
    if row["preheat"] + 15 < spec["preheat_c"]:
        score += 0.8
    if spec["pwht"] and not row["pwht"]:
        score += 0.8
    return float(score)


def _auroc(scores, labels) -> float:
    y = np.asarray(labels, dtype=int)
    s = np.asarray(scores, dtype=float)
    if len(np.unique(y)) < 2:
        return float("nan")
    if float(np.std(s)) < 1e-9:
        return 0.5
    return float(roc_auc_score(y, s))


def _recall_at_fraction(scores, labels, fraction: float) -> float:
    order = np.argsort(-np.asarray(scores))
    y = np.asarray(labels, dtype=int)
    k = max(1, int(round(len(y) * fraction)))
    chosen = order[:k]
    total = int(y.sum())
    if total == 0:
        return float("nan")
    return float(y[chosen].sum() / total)


def group_seams(records: list[dict]) -> list[dict]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for row in records:
        groups[row["seam_id"]].append(row)
    seams = []
    for seam_id, passes in groups.items():
        top = max(passes, key=lambda item: item.get("p_defect", 0.0))
        types = sorted({p["defect_type"] for p in passes if p["defect"]})
        seams.append(
            {
                "seam_id": seam_id,
                "passes": passes,
                "top": top,
                "p_defect": top.get("p_defect", 0.0),
                "band": top.get("band", band_for(top.get("p_defect", 0.0))),
                "seam_defect": any(p["defect"] for p in passes),
                "defect_types": types,
                "in_wps": all(p["in_wps"] for p in passes),
                "consequence": consequence(top),
            }
        )
    return seams


def _grid_rows(case: dict) -> list[dict]:
    nom = NOMINAL[case["process"]]
    spec = MATERIALS[case["material"]]
    currents = np.linspace(nom["I"] * 0.72, nom["I"] * 1.28, 8)
    voltages = np.linspace(nom["V"] * 0.90, nom["V"] * 1.12, 5)
    speeds = np.linspace(nom["S"] * 0.62, nom["S"] * 1.42, 8)
    lo, hi_max = hi_envelope(case["thickness"])
    preheat = max(float(case.get("preheat", spec["preheat_c"])), float(spec["preheat_c"]))
    pwht = True if spec["pwht"] else bool(case.get("pwht", False))
    low_h = True
    rows = []
    for current in currents:
        for voltage in voltages:
            for speed in speeds:
                hi = heat_input(float(voltage), float(current), float(speed))
                if hi < lo or hi > hi_max:
                    continue
                row = _row_from_case(
                    case,
                    current=float(current),
                    voltage=float(voltage),
                    speed=float(speed),
                    heat_input_value=hi,
                    preheat=preheat,
                    pwht=pwht,
                    low_hydrogen=low_h,
                )
                row["_meta"] = {
                    "current": float(current),
                    "voltage": float(voltage),
                    "speed": float(speed),
                    "heat_input": hi,
                    "preheat": preheat,
                    "pwht": pwht,
                    "low_hydrogen": low_h,
                }
                rows.append(row)
    return rows


def recommend_case(model, case: dict) -> dict:
    """شبکهٔ پارامتر فرآیند را می‌گردد و کم‌ریسک‌ترین نقطهٔ داخل پنجره را برمی‌گرداند."""
    rows = _grid_rows(case)
    if not rows:
        raise RuntimeError("هیچ نقطه‌ای داخل پنجره حرارت ورودی نبود")
    dists = predict_many(model, rows)
    best = None
    for row, dist in zip(rows, dists):
        p_def = 1.0 - dist.get("sound", 0.0)
        candidate = {**row["_meta"], "p_defect": p_def, "probs": dist, "in_envelope": True}
        if best is None or p_def < best["p_defect"] - 1e-4 or (
            abs(p_def - best["p_defect"]) <= 0.01 and candidate["speed"] > best["speed"]
        ):
            best = candidate
    return best


def _row_from_case(case: dict, **overrides) -> dict:
    spec = MATERIALS[case["material"]]
    nom = NOMINAL[case["process"]]
    current = float(overrides.get("current", case.get("current", nom["I"])))
    voltage = float(overrides.get("voltage", case.get("voltage", nom["V"])))
    speed = float(overrides.get("speed", case.get("speed", nom["S"])))
    hi = float(overrides.get("heat_input_value", heat_input(voltage, current, speed)))
    preheat = float(overrides.get("preheat", case.get("preheat", spec["preheat_c"])))
    row = {
        "thickness": float(case["thickness"]),
        "current": current,
        "voltage": voltage,
        "speed": speed,
        "heat_input": hi,
        "preheat": preheat,
        "interpass": float(case.get("interpass", preheat + 30)),
        "ambient": float(case.get("ambient", 28)),
        "humidity": float(case.get("humidity", 50)),
        "wind": float(case.get("wind", 0.6)),
        "welder_skill": float(case.get("welder_skill", 0.8)),
        "prior_defect_rate": float(case.get("prior_defect_rate", 0.08)),
        "carbon_eq": spec["ce"],
        "low_hydrogen": bool(overrides.get("low_hydrogen", case.get("low_hydrogen", True))),
        "pwht": bool(overrides.get("pwht", case.get("pwht", spec["pwht"]))),
        "process": case["process"],
        "material": case["material"],
        "joint": case.get("joint", "V-groove"),
        "position": case.get("position", "1G"),
        "design_pressure": float(case.get("design_pressure", 20)),
        "lethal": bool(case.get("lethal", False)),
        "joint_category": case.get("joint_category", "circumferential"),
    }
    return row


def nominal_case_prediction(model, case: dict) -> dict:
    nom = NOMINAL[case["process"]]
    spec = MATERIALS[case["material"]]
    # دستورالعمل ثابت، پیش‌گرم جنس را رعایت می‌کند؛ وگرنه خودش خارج از WPS است.
    preheat = max(float(spec["preheat_c"]), float(case.get("preheat", spec["preheat_c"])))
    row = _row_from_case(
        case,
        current=nom["I"],
        voltage=nom["V"],
        speed=nom["S"],
        preheat=preheat,
        pwht=bool(spec["pwht"]),
        low_hydrogen=True,
    )
    row["heat_input"] = heat_input(nom["V"], nom["I"], nom["S"])
    dist = _proba_row(model, row)
    lo, hi_max = hi_envelope(case["thickness"])
    hi = row["heat_input"]
    return {
        "current": nom["I"],
        "voltage": nom["V"],
        "speed": nom["S"],
        "heat_input": hi,
        "preheat": preheat,
        "pwht": bool(spec["pwht"]),
        "low_hydrogen": True,
        "p_defect": 1.0 - dist.get("sound", 0.0),
        "probs": dist,
        "in_envelope": lo <= hi <= hi_max,
    }


def optimizer_grid() -> list[dict]:
    """ترکیب‌هایی که حرارت دستورالعمل ثابت با ضخامت جور نیست، به‌علاوهٔ چند نقطهٔ معمولی."""
    grid = []
    for material in MATERIAL_NAMES:
        for process in PROCESSES:
            if MATERIALS[material]["family"] == "ss" and process in {"SAW", "SMAW"}:
                continue
            for thickness, position in ((10, "1G"), (18, "3G"), (28, "5G"), (36, "2G")):
                if process in {"GTAW", "SMAW"} and thickness > 24:
                    continue
                if process == "SAW" and thickness < 16:
                    continue
                grid.append(
                    {
                        "material": material,
                        "process": process,
                        "thickness": thickness,
                        "position": position,
                        "joint": "V-groove",
                        "humidity": 48,
                        "wind": 0.5,
                        "welder_skill": 0.82,
                        "prior_defect_rate": 0.06,
                        "ambient": 26,
                    }
                )
    return grid


def evaluate_optimizer(model) -> dict:
    reductions = []
    inside = 0
    total = 0
    examples = []
    for case in optimizer_grid():
        nominal = nominal_case_prediction(model, case)
        best = recommend_case(model, case)
        reductions.append(nominal["p_defect"] - best["p_defect"])
        total += 1
        inside += int(best["in_envelope"])
        if len(examples) < 6:
            examples.append(
                {
                    "material": case["material"],
                    "process": case["process"],
                    "thickness": case["thickness"],
                    "nominal_p": round(nominal["p_defect"], 4),
                    "best_p": round(best["p_defect"], 4),
                    "nominal_hi": round(nominal["heat_input"], 3),
                    "best_hi": round(best["heat_input"], 3),
                    "nominal_in_envelope": nominal["in_envelope"],
                }
            )
    return {
        "reduction": float(np.mean(reductions)),
        "in_envelope": inside / total,
        "cases": total,
        "examples": examples,
    }


def root_causes(records: list[dict], defect_type: str = "lack_of_fusion", in_wps_only: bool = True) -> list[dict]:
    pool = [r for r in records if (r["in_wps"] if in_wps_only else True)]
    defective = [r for r in pool if r["defect"] and r["defect_type"] == defect_type]
    sound = [r for r in pool if not r["defect"]]
    if len(defective) < 8 or len(sound) < 8:
        return []

    candidates: list[tuple[str, str, str]] = []
    for row in pool:
        candidates.append((f"welder:{row['welder_id']}", f"جوشکار {row['welder_id']}", "welder"))
        candidates.append((f"position:{row['position']}", f"موقعیت {row['position']}", "position"))
        candidates.append((f"process:{row['process']}", f"فرآیند {row['process']}", "process"))
        candidates.append((f"material:{row['material']}", row["material"], "material"))
        if not row["low_hydrogen"]:
            candidates.append(("consumable:high-hydrogen", "مصرفی هیدروژن‌بالا", "consumable"))
        if row["humidity"] >= 70:
            candidates.append(("env:humidity-high", "رطوبت بالای ۷۰ درصد", "environment"))
        if row["wind"] >= 2:
            candidates.append(("env:wind", "باد مؤثر بر گاز محافظ", "environment"))
        star = hi_star(row["thickness"])
        if row["heat_input"] < 0.85 * star:
            candidates.append(("heat:low", "حرارت ورودی پایین‌تر از هدف ضخامت", "heat"))
        if row["welder_id"] == PLANTED_WELDER and row["position"] == PLANTED_POSITION:
            candidates.append(("pair:W-07|6G", "جوشکار W-07 در موقعیت 6G", "interaction"))
        else:
            # سطح تعامل برای بقیهٔ جفت‌های پرتکرار هم ساخته می‌شود
            candidates.append(
                (
                    f"pair:{row['welder_id']}|{row['position']}",
                    f"جوشکار {row['welder_id']} در موقعیت {row['position']}",
                    "interaction",
                )
            )

    # یکتا
    seen = {}
    for key, label, kind in candidates:
        seen[key] = (label, kind)

    n_def = len(defective)
    n_sound = len(sound)

    def has(row: dict, key: str) -> bool:
        if key.startswith("welder:"):
            return row["welder_id"] == key.split(":", 1)[1]
        if key.startswith("position:"):
            return row["position"] == key.split(":", 1)[1]
        if key.startswith("process:"):
            return row["process"] == key.split(":", 1)[1]
        if key.startswith("material:"):
            return row["material"] == key.split(":", 1)[1]
        if key == "consumable:high-hydrogen":
            return not row["low_hydrogen"]
        if key == "env:humidity-high":
            return row["humidity"] >= 70
        if key == "env:wind":
            return row["wind"] >= 2
        if key == "heat:low":
            return row["heat_input"] < 0.85 * hi_star(row["thickness"])
        if key.startswith("pair:"):
            welder, position = key.split(":", 1)[1].split("|")
            return row["welder_id"] == welder and row["position"] == position
        return False

    ranked = []
    for key, (label, kind) in seen.items():
        support = sum(1 for row in defective if has(row, key))
        if support < 8:
            continue
        p_def = support / n_def
        p_sound = sum(1 for row in sound if has(row, key)) / n_sound
        lift = p_def / max(p_sound, 1e-3)
        ranked.append(
            {
                "id": key,
                "label": label,
                "kind": kind,
                "support": support,
                "lift": float(lift),
                "share_of_defects": float(p_def),
                "action": _action(kind, key, defect_type),
            }
        )
    ranked.sort(key=lambda item: item["lift"] * np.sqrt(item["support"]), reverse=True)
    return ranked[:8]


def _action(kind: str, key: str, defect_type: str) -> str:
    defect_name = TYPE_FA.get(defect_type, defect_type)
    if kind == "interaction" or kind == "welder":
        return (
            f"برای نقص «{defect_name}»، این جوشکار در وضعیت ذکرشده آزمون تأیید صلاحیت دوباره بدهد "
            "و تا قبل از قبولی، درزهای مشابه به جوشکار دیگر سپرده شود."
        )
    if kind == "position":
        return "پارامتر و زاویهٔ الکترود مخصوص این موقعیت بازنگری شود؛ نمونهٔ آزمایشی قبل از ادامهٔ ساخت جوش داده شود."
    if kind == "environment" and "wind" in key:
        return "جوشکاری با گاز محافظ پشت بادگیر یا چادر انجام شود و در باد بالاتر از حد، فرآیند متوقف گردد."
    if kind == "environment":
        return "الکترود کم‌هیدروژن خشک‌شده جایگزین شود و رطوبت کارگاه در شیفت‌های مرطوب ثبت و محدود گردد."
    if kind == "consumable":
        return "بچ الکترود هیدروژن‌بالا قرنطینه شود و خشک‌کن الکترود برای شیفت‌های بعدی الزام گردد."
    if kind == "heat":
        return "حرارت ورودی این ترکیب ضخامت و فرآیند به پنجرهٔ هدف برگردد؛ سرعت پیشروی و جریان با هم تنظیم شوند."
    if kind == "material":
        return "برگه جوش همین جنس بازبینی شود، به‌ویژه پیش‌گرم، بین پاسی و عملیات حرارتی پس از جوش."
    return "این عامل در جلسهٔ بازنگری کیفیت ساخت بررسی شود."


def inspection_plan(records: list[dict], budget: float = INSPECTION_BUDGET) -> dict:
    test = [r for r in records if r["is_test"]]
    seams = group_seams(test)
    for seam in seams:
        seam["score"] = seam["p_defect"] * seam["consequence"]
        seam["method"] = ndt_method(seam["top"], seam["top"].get("probs", {}))
    ordered = sorted(seams, key=lambda item: item["score"], reverse=True)
    k = max(1, int(round(len(ordered) * budget)))
    chosen = ordered[:k]
    defective = [s for s in ordered if s["seam_defect"]]
    caught = [s for s in chosen if s["seam_defect"]]
    recall = len(caught) / len(defective) if defective else float("nan")
    weight_total = sum(s["consequence"] for s in defective)
    weight_caught = sum(s["consequence"] for s in caught)
    weighted = weight_caught / weight_total if weight_total else float("nan")
    # چند نمونه‌گیری یکنواخت برای خط پایه
    rng = np.random.default_rng(14)
    random_recalls = []
    idx = np.arange(len(ordered))
    for _ in range(30):
        pick = rng.choice(idx, size=k, replace=False)
        hit = sum(1 for i in pick if ordered[int(i)]["seam_defect"])
        random_recalls.append(hit / len(defective) if defective else float("nan"))
    items = []
    for rank, seam in enumerate(chosen, start=1):
        top = seam["top"]
        items.append(
            {
                "rank": rank,
                "seam_id": seam["seam_id"],
                "equipment_tag": top["equipment_tag"],
                "equipment_title": top["equipment_title"],
                "service": top["service"],
                "process": top["process"],
                "material": top["material"],
                "thickness": top["thickness"],
                "position": top["position"],
                "p_defect": seam["p_defect"],
                "band": seam["band"],
                "consequence": seam["consequence"],
                "score": seam["score"],
                "method": seam["method"],
                "seam_defect": seam["seam_defect"],
                "defect_types": seam["defect_types"],
                "lethal": top["lethal"],
            }
        )
    return {
        "budget": budget,
        "seams": len(ordered),
        "selected": k,
        "defective_seams": len(defective),
        "caught": len(caught),
        "recall": float(recall),
        "random_recall": float(np.mean(random_recalls)),
        "weighted_capture": float(weighted),
        "items": items,
    }


def local_drivers(model, row: dict) -> list[dict]:
    """اختلاف احتمال نسبت به یک مرجع کم‌ریسک‌تر، برای توضیح همان پاس."""
    base = 1.0 - _proba_row(model, row).get("sound", 0.0)
    spec = MATERIALS[row["material"]]
    nom = NOMINAL[row["process"]]
    refs = [
        ("wind", "باد کارگاه", {**row, "wind": 0.4}),
        ("humidity", "رطوبت", {**row, "humidity": 45}),
        ("preheat", "پیش‌گرم ناکافی", {**row, "preheat": max(row["preheat"], spec["preheat_c"] + 10)}),
        ("speed", "سرعت پیشروی", {**row, "speed": nom["S"], "heat_input": heat_input(row["voltage"], row["current"], nom["S"])}),
        ("current", "جریان", {**row, "current": nom["I"], "heat_input": heat_input(row["voltage"], nom["I"], row["speed"])}),
        ("low_hydrogen", "مصرفی کم‌هیدروژن", {**row, "low_hydrogen": True}),
        ("pwht", "عملیات حرارتی", {**row, "pwht": True if spec["pwht"] else row["pwht"]}),
        ("skill", "مهارت جوشکار", {**row, "welder_skill": max(row["welder_skill"], 0.88), "prior_defect_rate": min(row["prior_defect_rate"], 0.05)}),
    ]
    found = []
    for key, label, alt in refs:
        p_alt = 1.0 - _proba_row(model, alt).get("sound", 0.0)
        delta = base - p_alt
        if delta > 0.015:
            found.append({"key": key, "label": label, "delta": float(delta)})
    found.sort(key=lambda item: item["delta"], reverse=True)
    return found[:4]


def evaluate(model, records: list[dict], model_nowind=None) -> dict:
    if model_nowind is None:
        model_nowind = fit_model(records, drop=FEATURE_DROP_WIND)
    test = [r for r in records if r["is_test"]]
    if "p_defect" not in test[0]:
        attach_predictions(model, records)
        test = [r for r in records if r["is_test"]]
    y = [1 if r["defect"] else 0 for r in test]
    scores = [r["p_defect"] for r in test]
    in_wps_rows = [r for r in test if r["in_wps"]]
    auroc = _auroc(scores, y)
    auroc_wps = _auroc([r["p_defect"] for r in in_wps_rows], [1 if r["defect"] else 0 for r in in_wps_rows])
    baseline = _auroc(
        [wps_baseline_score(r) for r in in_wps_rows],
        [1 if r["defect"] else 0 for r in in_wps_rows],
    )
    nowind_dists = predict_many(model_nowind, in_wps_rows, drop=FEATURE_DROP_WIND)
    nowind_scores = [1.0 - d.get("sound", 0.0) for d in nowind_dists]
    auroc_nowind = _auroc(nowind_scores, [1 if r["defect"] else 0 for r in in_wps_rows])
    recall30 = _recall_at_fraction(scores, y, 0.30)
    opt = evaluate_optimizer(model)
    rca = root_causes(records, "lack_of_fusion", in_wps_only=True)
    rca_hit = any(item["id"] == "pair:W-07|6G" for item in rca[:3])
    plan = inspection_plan(records, INSPECTION_BUDGET)
    metrics = {
        "auroc_test": auroc,
        "auroc_in_wps": auroc_wps,
        "auroc_wps_baseline_in_wps": baseline,
        "auroc_in_wps_without_wind": auroc_nowind,
        "wind_ablation_gap": auroc_wps - auroc_nowind,
        "recall_at_30": recall30,
        "optimizer_reduction": opt["reduction"],
        "optimizer_in_envelope": opt["in_envelope"],
        "inspection_recall": plan["recall"],
        "inspection_weighted": plan["weighted_capture"],
        "inspection_random": plan["random_recall"],
        "rca_hit": rca_hit,
        "rca_top": [item["id"] for item in rca[:3]],
    }
    gates = {}
    for key, mode in GATES:
        gates[key] = {
            "value": metrics[key],
            "threshold": THRESHOLDS.get(key),
            "mode": mode,
            "passed": gate_passed(key, metrics[key], mode),
        }
    test_seams = group_seams(test)
    alarm = [s for s in test_seams if s["p_defect"] >= ALARM_P]
    confusion = {
        "hit": sum(1 for s in alarm if s["seam_defect"]),
        "false_alarm": sum(1 for s in alarm if not s["seam_defect"]),
        "miss": sum(1 for s in test_seams if s["seam_defect"] and s["p_defect"] < ALARM_P),
        "sound_clear": sum(1 for s in test_seams if not s["seam_defect"] and s["p_defect"] < ALARM_P),
    }
    observed = sum(1 for r in test if r["defect"]) / len(test)
    return {
        "metrics": {k: (bool(v) if isinstance(v, (bool, np.bool_)) else v) for k, v in metrics.items()},
        "gates": gates,
        "passed": all(item["passed"] for item in gates.values()),
        "optimizer_examples": opt["examples"],
        "rca_top_detail": rca[:5],
        "inspection_summary": {
            "budget": plan["budget"],
            "seams": plan["seams"],
            "selected": plan["selected"],
            "defective_seams": plan["defective_seams"],
            "caught": plan["caught"],
            "recall": plan["recall"],
            "random_recall": plan["random_recall"],
            "weighted_capture": plan["weighted_capture"],
        },
        "confusion": confusion,
        "test_passes": len(test),
        "test_seams": len(test_seams),
        "train_passes": sum(1 for r in records if not r["is_test"]),
        "observed_defect_rate": observed,
        "in_wps_test_passes": len(in_wps_rows),
        "in_wps_defect_rate": (
            sum(1 for r in in_wps_rows if r["defect"]) / len(in_wps_rows) if in_wps_rows else float("nan")
        ),
    }


def what_if(model, base: dict, overrides: dict) -> dict:
    row = dict(base)
    for key in ("current", "voltage", "speed", "preheat", "humidity", "wind", "interpass", "ambient"):
        if key in overrides and overrides[key] is not None:
            row[key] = float(overrides[key])
    for key in ("low_hydrogen", "pwht"):
        if key in overrides and overrides[key] is not None:
            row[key] = bool(overrides[key])
    row["heat_input"] = heat_input(row["voltage"], row["current"], row["speed"])
    row["in_wps"] = in_wps(row)
    dist = _proba_row(model, row)
    p_def = 1.0 - dist.get("sound", 0.0)
    lo, hi_max = hi_envelope(row["thickness"])
    return {
        "p_defect": p_def,
        "band": band_for(p_def),
        "band_fa": BAND_FA[band_for(p_def)],
        "probs": dist,
        "heat_input": row["heat_input"],
        "in_wps": row["in_wps"],
        "in_envelope": lo <= row["heat_input"] <= hi_max,
        "envelope": [lo, hi_max],
        "drivers": local_drivers(model, row),
        "method": ndt_method(row, dist),
    }


def rationale(nominal: dict, best: dict, case: dict) -> list[str]:
    notes = []
    lo, hi_max = hi_envelope(case["thickness"])
    if not nominal["in_envelope"] and best["in_envelope"]:
        notes.append(
            f"حرارت ورودی دستورالعمل ثابت ({nominal['heat_input']:.2f}) بیرون پنجرهٔ {lo:.2f} تا {hi_max:.2f} بود و تنظیم پیشنهادی داخل پنجره است."
        )
    elif abs(best["heat_input"] - hi_star(case["thickness"])) < abs(nominal["heat_input"] - hi_star(case["thickness"])):
        notes.append("حرارت ورودی به هدف این ضخامت نزدیک‌تر شد.")
    if best["preheat"] > nominal["preheat"] + 1:
        notes.append("پیش‌گرم تا حداقل جنس بالا برده شد.")
    if best["heat_input"] + 0.05 < nominal["heat_input"]:
        notes.append("حرارت ورودی کمتر شد تا حرارت اضافی و بریدگی کناره پایین بیاید.")
    elif best["heat_input"] > nominal["heat_input"] + 0.05:
        notes.append("حرارت ورودی بیشتر شد تا ذوب و نفوذ دیواره کامل‌تر شود.")
    delta = nominal["p_defect"] - best["p_defect"]
    if delta < 0.03:
        notes.append("دستورالعمل ثابت برای این ضخامت از قبل داخل ناحیه کم‌ریسک است و تغییر پارامتر سود کمی دارد.")
    else:
        notes.append(f"احتمال نقص از {nominal['p_defect']:.0%} به {best['p_defect']:.0%} می‌رسد (کاهش {delta:.0%}).")
    if case.get("wind", 0) >= 2 and case["process"] in GAS_SHIELD:
        notes.append("باد هنوز روی گاز محافظ اثر دارد؛ چادر یا توقف، مکمل تنظیم الکتریکی است.")
    return notes
