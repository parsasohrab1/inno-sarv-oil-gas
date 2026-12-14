"""مدل‌های نه ماژول و ارزیابی آن‌ها روی کارگاه شبیه‌سازی‌شده."""

import os

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "8")

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score, roc_auc_score

from cmai.domain import (
    ACTION_FA,
    FAMILIES,
    FAMILIES_ORDER,
    PLANTED_SUPPLIER,
    SUPPLIERS,
    absolute_of,
    best_action,
    in_envelope,
    objective,
    off_window,
    rel_of,
)
from cmai.protocol import ACTIVITY_FAIL, ALERT_P, INSPECTION_BUDGET, GATES, gate_passed

PRIVATE = {
    "kind_mfg",
    "kind_ops",
    "k",
    "lab_true",
    "snapshots",
    "reversible",
}


def _one_hot(value, order):
    return [1.0 if value == item else 0.0 for item in order]


def feature_rd(row):
    values = [
        row["raw_metal_rel"],
        row["calcination_rel"],
        row["dry_rel"],
        row["mix_rel"],
    ]
    values.extend(_one_hot(row["family"], FAMILIES_ORDER))
    return values


def feature_synth(row):
    values = feature_rd(row)
    values.extend(_one_hot(row["supplier"], SUPPLIERS))
    return values


def _decay_drivers(row):
    """محرک‌های افت که از دما، نسبت خوراک و سمّ خوراک حساب می‌شوند."""
    spec = FAMILIES[row["family"]]
    tos_scale = row["tos"] / 360.0
    t_excess = max(0.0, row["t_rel"] - 1.06)
    ratio_short = max(0.0, 0.90 - row["ratio_rel"]) if spec["coke"] else 0.0
    sulfur_hit = row["poison"] if spec["poison"] == "sulfur" and row["poison"] >= 2.0 else 0.0
    metals_hit = row["metals"] if spec["poison"] == "metals" and row["metals"] >= 3.0 else 0.0
    return [
        t_excess,
        ratio_short,
        sulfur_hit,
        metals_hit,
        t_excess * tos_scale,
        ratio_short * tos_scale,
        sulfur_hit * tos_scale,
        metals_hit * tos_scale,
    ]


def feature_perf(row):
    values = [
        row["lab_activity"],
        row["bet_rel"],
        row["metal_rel"],
        row["crush_rel"],
        row["moisture"],
        row["t_rel"],
        row["p_rel"],
        row["ratio_rel"],
        row["poison"],
        row["metals"],
        row["tos"] / 360.0,
        row["t_rel"] if row["family"] == "MEOH" else 0.0,
        row["ratio_rel"] if row["family"] == "MEOH" else 0.0,
        *_decay_drivers(row),
    ]
    values.extend(_one_hot(row["family"], FAMILIES_ORDER))
    return values


def feature_life(row):
    values = feature_perf(row)
    values.append(row["activity"])
    return values


def _matrix(rows, builder):
    return np.asarray([builder(row) for row in rows], dtype=float)


def _regressor(seed):
    return HistGradientBoostingRegressor(
        max_iter=160,
        learning_rate=0.08,
        max_depth=6,
        min_samples_leaf=8,
        random_state=seed,
    )


def _classifier(seed):
    return HistGradientBoostingClassifier(
        max_iter=140,
        learning_rate=0.08,
        max_depth=6,
        min_samples_leaf=6,
        random_state=seed,
    )


def _train_snapshots(charges):
    rows = []
    for charge in charges:
        if charge["test"]:
            continue
        for snap in charge["snapshots"]:
            row = dict(charge)
            row.update(snap)
            rows.append(row)
    return rows


def _point(charge, **overrides):
    row = {
        "family": charge["family"],
        "lab_activity": charge["lab_activity"],
        "bet_rel": charge["bet_rel"],
        "metal_rel": charge["metal_rel"],
        "crush_rel": charge["crush_rel"],
        "moisture": charge["moisture"],
        "t_rel": charge["t_rel"],
        "p_rel": charge["p_rel"],
        "ratio_rel": charge["ratio_rel"],
        "poison": charge["poison"],
        "metals": charge["metals"],
        "tos": charge["tos"],
        "activity": charge["activity"],
        "supplier": charge["supplier"],
        "raw_metal_rel": charge["raw_metal_rel"],
        "calcination_rel": charge["calcination_rel"],
        "dry_rel": charge["dry_rel"],
        "mix_rel": charge["mix_rel"],
    }
    row.update(overrides)
    return row


class CatalystMind:
    def __init__(self, seed):
        self.seed = seed
        self.spec = _classifier(seed)
        self.lab = HistGradientBoostingRegressor(
            max_iter=120,
            learning_rate=0.08,
            max_depth=3,
            min_samples_leaf=15,
            random_state=seed + 1,
        )
        self.activity = _regressor(seed + 2)
        self.selectivity = _regressor(seed + 3)
        self.fast = _classifier(seed + 4)
        self.rul = _regressor(seed + 5)
        self.decay = _regressor(seed + 6)
        self.reversible = _classifier(seed + 7)

    def fit(self, batches, charges):
        train_b = [row for row in batches if not row["test"]]
        train_c = [row for row in charges if not row["test"]]
        snaps = _train_snapshots(charges)
        self.spec.fit(_matrix(train_b, feature_synth), np.array([int(row["spec_fail"]) for row in train_b]))
        self.lab.fit(_matrix(train_b, feature_rd), np.array([row["lab_activity"] for row in train_b]))
        self.activity.fit(_matrix(snaps, feature_perf), np.array([row["activity"] for row in snaps]))
        self.selectivity.fit(_matrix(snaps, feature_perf), np.array([row["selectivity"] for row in snaps]))
        self.fast.fit(_matrix(train_c, feature_life), np.array([int(row["fast"]) for row in train_c]))
        self.rul.fit(_matrix(train_c, feature_life), np.array([row["rul"] for row in train_c], dtype=float))
        self.decay.fit(_matrix(train_c, feature_perf), np.array([row["k"] for row in train_c], dtype=float))
        self.reversible.fit(_matrix(train_c, feature_perf), np.array([int(row["reversible"]) for row in train_c]))
        return self

    def predict_perf(self, row):
        frame = _matrix([row], feature_perf)
        activity = float(np.clip(self.activity.predict(frame)[0], 0.04, 0.99))
        selectivity = float(np.clip(self.selectivity.predict(frame)[0], 0.40, 0.99))
        return activity, selectivity

    def predict_perf_many(self, rows):
        frame = _matrix(rows, feature_perf)
        activity = np.clip(self.activity.predict(frame), 0.04, 0.99)
        selectivity = np.clip(self.selectivity.predict(frame), 0.40, 0.99)
        return activity, selectivity


def _spearman(left, right):
    def rank(values):
        order = np.argsort(values)
        ranks = np.empty(len(values), dtype=float)
        ranks[order] = np.arange(len(values))
        return ranks

    y = rank(np.asarray(left, dtype=float))
    p = rank(np.asarray(right, dtype=float))
    y = y - y.mean()
    p = p - p.mean()
    denom = np.sqrt((y * y).sum() * (p * p).sum())
    if denom <= 0:
        return 0.0
    return float((y * p).sum() / denom)


def _recall_at(y_true, scores, fraction, higher=True):
    y = np.asarray(y_true)
    s = np.asarray(scores, dtype=float)
    if y.sum() <= 0:
        return 0.0
    k = max(1, int(round(fraction * len(y))))
    order = np.argsort(-s if higher else s)
    return float(y[order[:k]].sum() / y.sum())


def attach(model, batches, charges):
    if batches:
        spec_p = model.spec.predict_proba(_matrix(batches, feature_synth))[:, 1]
        lab_hat = np.clip(model.lab.predict(_matrix(batches, feature_rd)), 0.04, 0.98)
        for row, p_spec, pred_lab in zip(batches, spec_p, lab_hat):
            row["p_spec"] = float(p_spec)
            row["pred_lab"] = float(pred_lab)
    if not charges:
        return
    act, sel = model.predict_perf_many(charges)
    life = _matrix(charges, feature_life)
    ops = _matrix(charges, feature_perf)
    p_fast = model.fast.predict_proba(life)[:, 1]
    pred_rul = np.clip(model.rul.predict(life), 15, 720)
    pred_k = np.clip(model.decay.predict(ops), 1e-5, 0.02)
    p_rev = model.reversible.predict_proba(ops)[:, 1]
    for row, a, s, pf, rul, k_hat, prev in zip(charges, act, sel, p_fast, pred_rul, pred_k, p_rev):
        row["pred_activity"] = float(a)
        row["pred_selectivity"] = float(s)
        row["pred_yield"] = float(a * s)
        row["p_fast"] = float(pf)
        row["pred_rul"] = float(rul)
        row["pred_k"] = float(k_hat)
        row["p_reversible"] = float(prev)
        action, costs = best_action(row["lab_activity"], float(k_hat), bool(prev >= 0.5), row["tos"])
        row["pred_action"] = action
        row["pred_cost"] = float(costs[action])
        true_action, true_costs = best_action(row["lab_activity"], row["k"], bool(row["reversible"]), row["tos"])
        row["true_action"] = true_action
        row["true_cost"] = float(true_costs[true_action])


def root_causes(batches, charges, event):
    if event == "fast":
        rows = [row for row in charges if row["test"]]
        event_fn = lambda row: row["fast"]
        factors = [
            ("poison:high", "گوگرد خوراک بالا", lambda row: row["poison"] >= 2.0),
            ("metals:high", "فلزات خوراک بالا", lambda row: row["metals"] >= 3.0),
            ("ratio:low", "نسبت خوراک پایین", lambda row: row["ratio_rel"] < 0.90),
            ("temperature:high", "دمای بالا", lambda row: row["t_rel"] > 1.06),
        ]
    else:
        rows = [row for row in batches if row["test"]]
        if event == "spec":
            event_fn = lambda row: row["spec_fail"]
        else:
            event_fn = lambda row: event in row["fail_reasons"]
        factors = [
            (f"supplier:{PLANTED_SUPPLIER}", f"تأمین‌کننده {PLANTED_SUPPLIER}", lambda row: row["supplier"] == PLANTED_SUPPLIER),
            ("calcination:high", "کلسیناسیون بالا", lambda row: row["calcination_rel"] >= 1.15),
            ("metal:low", "فلز ماده اولیه کم", lambda row: row["raw_metal_rel"] < 0.85),
            ("drying:low", "خشک‌کردن ناکافی", lambda row: row["dry_rel"] < 0.80),
        ]
    flagged = [row for row in rows if event_fn(row)]
    sound = [row for row in rows if not event_fn(row)]
    found = []
    for fid, title, fn in factors:
        support = sum(1 for row in flagged if fn(row))
        if support < 8 or not flagged:
            continue
        p_event = support / len(flagged)
        p_sound = sum(1 for row in sound if fn(row)) / max(len(sound), 1)
        found.append({
            "id": fid,
            "title": title,
            "support": support,
            "lift": p_event / max(p_sound, 1e-3),
            "p_event": p_event,
            "p_sound": p_sound,
        })
    found.sort(key=lambda item: -item["lift"])
    return found


def _grid(charge):
    rows = []
    points = []
    for t_rel in np.linspace(0.97, 1.04, 6):
        for p_rel in (0.95, 1.0, 1.06):
            for ratio_rel in (0.98, 1.05, 1.12, 1.20):
                if not in_envelope(t_rel, p_rel, ratio_rel):
                    continue
                points.append((float(t_rel), float(p_rel), float(ratio_rel)))
                rows.append(_point(charge, t_rel=float(t_rel), p_rel=float(p_rel), ratio_rel=float(ratio_rel), tos=60))
    return points, rows


def recommend(model, charge):
    points, near = _grid(charge)
    far = [_point(charge, t_rel=t, p_rel=p, ratio_rel=r, tos=360) for t, p, r in points]
    act_near, sel_near = model.predict_perf_many(near)
    act_far, _ = model.predict_perf_many(far)
    best_index = 0
    best_score = -1e9
    for index, (t_rel, p_rel, ratio_rel) in enumerate(points):
        score = objective(act_near[index], sel_near[index], act_far[index], t_rel, p_rel)
        if score > best_score:
            best_score = score
            best_index = index
    t_rel, p_rel, ratio_rel = points[best_index]
    current_near = _point(charge, tos=60)
    current_far = _point(charge, tos=360)
    cur_a, cur_s = model.predict_perf(current_near)
    cur_later, _ = model.predict_perf(current_far)
    current_score = objective(cur_a, cur_s, cur_later, charge["t_rel"], charge["p_rel"])
    temperature, pressure, ratio = absolute_of(charge["family"], t_rel, p_rel, ratio_rel)
    return {
        "t_rel": t_rel,
        "p_rel": p_rel,
        "ratio_rel": ratio_rel,
        "temperature": temperature,
        "pressure": pressure,
        "ratio": ratio,
        "pred_activity": float(act_near[best_index]),
        "pred_selectivity": float(sel_near[best_index]),
        "pred_activity_later": float(act_far[best_index]),
        "score": float(best_score),
        "current_activity": cur_a,
        "current_selectivity": cur_s,
        "current_score": float(current_score),
        "in_envelope": bool(in_envelope(t_rel, p_rel, ratio_rel)),
        "gain": float((best_score - current_score) / max(abs(current_score), 0.05)),
    }


def rationale(charge, advice):
    notes = []
    spec = FAMILIES[charge["family"]]
    if advice["ratio_rel"] > charge["ratio_rel"] + 0.04:
        notes.append(f"نسبت {spec['ratio_fa']} به پنجرهٔ داخلی نزدیک شد تا افت خوراک و کک کمتر شود.")
    elif advice["ratio_rel"] + 0.04 < charge["ratio_rel"]:
        notes.append(f"نسبت {spec['ratio_fa']} کمی پایین آمد چون حاشیهٔ بالای پنجره سودی برای این شارژ نداشت.")
    if advice["t_rel"] + 0.015 < charge["t_rel"]:
        notes.append("دما پایین آمد تا سینترینگ، مصرف انرژی و افت انتخاب‌پذیری کمتر شود.")
    elif advice["t_rel"] > charge["t_rel"] + 0.015:
        notes.append("دما کمی بالا رفت تا فعالیت سردِ این نقطه جبران شود.")
    if advice["gain"] < 0.03:
        notes.append("شرایط فعلی داخل ناحیهٔ کم‌ریسک است و تغییر پارامتر سود کمی دارد.")
    else:
        notes.append(
            f"شاخص هدف از {advice['current_score']:.2f} به {advice['score']:.2f} می‌رسد "
            f"(بهبود نسبی {advice['gain'] * 100:.0f}٪)."
        )
    notes.append("این پنجره قاعدهٔ داخلی نمونه است، نه مجوز بهره‌برداری واحد.")
    return notes


def scenario(model, charge, temperature, pressure, ratio, poison, metals, tos):
    t_rel, p_rel, ratio_rel = rel_of(charge["family"], temperature, pressure, ratio)
    row = _point(
        charge,
        t_rel=t_rel,
        p_rel=p_rel,
        ratio_rel=ratio_rel,
        poison=poison,
        metals=metals,
        tos=tos,
    )
    activity, selectivity = model.predict_perf(row)
    curve = []
    curve_rows = [_point(charge, t_rel=t_rel, p_rel=p_rel, ratio_rel=ratio_rel, poison=poison, metals=metals, tos=step) for step in (0, 30, 90, 180, 360)]
    acts, sels = model.predict_perf_many(curve_rows)
    for step, act, sel in zip((0, 30, 90, 180, 360), acts, sels):
        curve.append({"tos": step, "activity": float(act), "selectivity": float(sel), "yield": float(act * sel)})
    nominal_rows = [_point(charge, t_rel=1.0, p_rel=1.0, ratio_rel=1.02, poison=0.2, metals=0.2, tos=tos)]
    nom_a, nom_s = model.predict_perf(nominal_rows[0])
    drivers = []
    if activity + 0.03 < nom_a:
        drivers.append("فعالیت این سناریو از نقطهٔ اسمی همان بهر پایین‌تر است.")
    if selectivity + 0.03 < nom_s:
        drivers.append("انتخاب‌پذیری این سناریو از نقطهٔ اسمی پایین‌تر است.")
    if t_rel > 1.06:
        drivers.append("دما بالاتر از پنجرهٔ داخلی است.")
    if ratio_rel < 0.90:
        drivers.append("نسبت خوراک پایین‌تر از پنجرهٔ داخلی است.")
    if poison >= 2 and FAMILIES[charge["family"]]["poison"] == "sulfur":
        drivers.append("گوگرد خوراک در ناحیهٔ مسمومیت است و با تنظیم دما جبران نمی‌شود.")
    if metals >= 3 and FAMILIES[charge["family"]]["poison"] == "metals":
        drivers.append("فلزات خوراک در ناحیهٔ افت فعالیت است.")
    if not drivers:
        drivers.append("سناریو نزدیک نقطهٔ اسمی همین بهر است.")
    return {
        "temperature": temperature,
        "pressure": pressure,
        "ratio": ratio,
        "t_rel": t_rel,
        "p_rel": p_rel,
        "ratio_rel": ratio_rel,
        "poison": poison,
        "metals": metals,
        "tos": tos,
        "pred_activity": activity,
        "pred_selectivity": selectivity,
        "pred_yield": activity * selectivity,
        "in_envelope": bool(in_envelope(t_rel, p_rel, ratio_rel)),
        "nominal_activity": nom_a,
        "nominal_selectivity": nom_s,
        "curve": curve,
        "drivers": drivers,
    }


def evaluate(model, batches, charges):
    test_b = [row for row in batches if row["test"]]
    test_c = [row for row in charges if row["test"]]
    snaps = []
    for charge in test_c:
        for snap in charge["snapshots"]:
            row = dict(charge)
            row.update(snap)
            snaps.append(row)
    pred_a, pred_s = model.predict_perf_many(snaps)
    y_a = np.array([row["activity"] for row in snaps])
    y_s = np.array([row["selectivity"] for row in snaps])
    meoh = np.array([row["family"] == "MEOH" for row in snaps])
    y_spec = np.array([int(row["spec_fail"]) for row in test_b])
    p_spec = np.array([row["p_spec"] for row in test_b])
    y_fast = np.array([int(row["fast"]) for row in test_c])
    p_fast = np.array([row["p_fast"] for row in test_c])
    y_lab = np.array([row["lab_activity"] for row in test_b])
    p_lab = np.array([row["pred_lab"] for row in test_b])
    fail = (y_lab < ACTIVITY_FAIL).astype(int)
    eligible = [row for row in test_c if off_window(row["t_rel"], row["ratio_rel"])]
    gains = []
    inside = []
    for row in eligible:
        advice = recommend(model, row)
        gains.append(advice["gain"])
        inside.append(1.0 if advice["in_envelope"] else 0.0)
    agreement = np.mean([row["pred_action"] == row["true_action"] for row in test_c]) if test_c else 0.0
    alert = p_fast >= ALERT_P
    hit = int(np.sum(alert & (y_fast == 1)))
    pred_pos = int(alert.sum())
    actual_pos = int(y_fast.sum())
    recall = hit / actual_pos if actual_pos else 0.0
    precision = hit / pred_pos if pred_pos else 0.0
    rca = root_causes(batches, charges, "crush")
    rca_hit = any(item["id"] == f"supplier:{PLANTED_SUPPLIER}" for item in rca[:3])
    metrics = {
        "activity_r2": float(r2_score(y_a, pred_a)),
        "activity_mae": float(mean_absolute_error(y_a, pred_a)),
        "selectivity_r2_meoh": float(r2_score(y_s[meoh], pred_s[meoh])) if meoh.sum() > 2 else 0.0,
        "spec_auroc": float(roc_auc_score(y_spec, p_spec)),
        "spec_recall_at_30": _recall_at(y_spec, p_spec, INSPECTION_BUDGET, higher=True),
        "deact_auroc": float(roc_auc_score(y_fast, p_fast)),
        "rul_spearman": _spearman([row["rul"] for row in test_c], [row["pred_rul"] for row in test_c]),
        "optimizer_gain": float(np.mean(gains)) if gains else 0.0,
        "optimizer_in_envelope": float(np.mean(inside)) if inside else 0.0,
        "rd_spearman": _spearman(y_lab, p_lab),
        "rd_fail_recall_bottom30": _recall_at(fail, p_lab, INSPECTION_BUDGET, higher=False),
        "regen_agreement": float(agreement),
        "monitor_recall": float(recall),
        "monitor_precision": float(precision),
        "rca_supplier_hit": bool(rca_hit),
    }
    gates = []
    passed = True
    for key, (mode, limit) in GATES.items():
        ok = gate_passed(key, metrics[key])
        passed = passed and ok
        gates.append({"key": key, "value": metrics[key], "mode": mode, "limit": limit, "passed": ok})
    summary = {
        "batches_test": len(test_b),
        "charges_test": len(test_c),
        "spec_fail_rate": float(np.mean(y_spec)),
        "fast_rate": float(np.mean(y_fast)),
        "eligible_optimizer": len(eligible),
        "meoh_snapshots": int(meoh.sum()),
    }
    return {"metrics": metrics, "gates": gates, "passed": passed, "summary": summary, "seed": model.seed}


def public_copy(row):
    return {key: value for key, value in row.items() if key not in PRIVATE and key != "true_action" and key != "true_cost"}


def economics(charges):
    test = [row for row in charges if row["test"]]
    by_family = []
    for family in FAMILIES_ORDER:
        rows = [row for row in test if row["family"] == family]
        if not rows:
            continue
        continue_cost = float(np.mean([
            best_action(row["lab_activity"], row["pred_k"], bool(row["p_reversible"] >= 0.5), row["tos"])[1]["continue"]
            for row in rows
        ]))
        chosen = float(np.mean([row["pred_cost"] for row in rows]))
        activity = float(np.mean([row["pred_activity"] for row in rows]))
        by_family.append({
            "family": family,
            "fa": FAMILIES[family]["fa"],
            "charges": len(rows),
            "mean_activity": activity,
            "continue_cost": continue_cost,
            "policy_cost": chosen,
            "saving_vs_continue": continue_cost - chosen,
            "regen_share": float(np.mean([row["pred_action"] == "regen" for row in rows])),
            "replace_share": float(np.mean([row["pred_action"] == "replace" for row in rows])),
            "continue_share": float(np.mean([row["pred_action"] == "continue" for row in rows])),
        })
    return {
        "unit": "شاخص نسبی شبیه‌سازی در افق ۱۸۰ روز، نه ریال",
        "families": by_family,
        "saving_vs_continue": float(np.mean([item["saving_vs_continue"] for item in by_family])) if by_family else 0.0,
    }


def plant_board(charges):
    test = [row for row in charges if row["test"]]
    board = []
    plants = {}
    for row in test:
        plants.setdefault(row["plant_id"], []).append(row)
    for plant_id, rows in plants.items():
        alerts = [row for row in rows if row["p_fast"] >= ALERT_P]
        gap = float(np.mean([row["lab_activity"] - row["activity"] for row in rows]))
        board.append({
            "plant_id": plant_id,
            "plant_fa": rows[0]["plant_fa"],
            "family": rows[0]["family"],
            "fa": FAMILIES[rows[0]["family"]]["fa"],
            "charges": len(rows),
            "alerts": len(alerts),
            "fast_observed": int(sum(1 for row in rows if row["fast"])),
            "mean_gap": gap,
            "mean_activity": float(np.mean([row["activity"] for row in rows])),
            "mean_lab": float(np.mean([row["lab_activity"] for row in rows])),
        })
    board.sort(key=lambda item: (-item["alerts"], item["plant_id"]))
    return board
