"""کارگاه مرتبط شبیه‌سازی‌شده برای نه ماژول CatalystMind.

داده، بایگانی تولید شرکت سرو نیست. هر بچ یک بهر ساخت است و هر شارژ
همان بهر را در یک واحد مشتری، در چند زمان کارکرد، دنبال می‌کند.
"""

import numpy as np

from cmai.domain import (
    DECISION_TOS,
    FAMILIES,
    FAMILIES_ORDER,
    PLANTED_SUPPLIER,
    SNAPSHOTS,
    SUPPLIERS,
    activity_at,
    plants_for,
    remaining_life,
    selectivity_of,
    spec_flags,
)

N_CAMPAIGNS = 12
TEST_FROM = 8
PER_FAMILY = 8


def _ops_quota(family, test):
    if family in ("H2-SR", "NH3-SR", "DRI"):
        counts = {"nominal": 4, "sulfur": 2, "coke": 1, "sinter": 1} if test else {"nominal": 3, "sulfur": 2, "coke": 2, "sinter": 1}
    elif family == "MEOH":
        counts = {"nominal": 4, "sulfur": 1, "sinter": 3} if test else {"nominal": 3, "sulfur": 2, "sinter": 3}
    else:
        counts = {"nominal": 4, "metals": 2, "sinter": 2} if test else {"nominal": 3, "metals": 3, "sinter": 2}
    labels = []
    for key, count in counts.items():
        labels.extend([key] * count)
    if len(labels) != PER_FAMILY:
        raise RuntimeError((family, test, len(labels)))
    return labels


def _mfg_quota(test):
    counts = (
        {"good": 28, "oversinter": 3, "wet": 3, "lean": 3, "planted": 3}
        if test
        else {"good": 22, "oversinter": 5, "wet": 4, "lean": 5, "planted": 4}
    )
    labels = []
    for key, count in counts.items():
        labels.extend([key] * count)
    if len(labels) != len(FAMILIES_ORDER) * PER_FAMILY:
        raise RuntimeError(len(labels))
    return labels


def _clip_noise(value, scale, rng, low, high):
    return float(np.clip(value + rng.normal(0.0, scale), low, high))


def _synthesis(kind, rng):
    raw = float(rng.uniform(0.96, 1.18))
    calc = float(rng.uniform(0.94, 1.06))
    dry = float(rng.uniform(0.94, 1.08))
    mix = float(rng.uniform(0.92, 1.08))
    if kind == "oversinter":
        calc = float(rng.uniform(1.20, 1.38))
    elif kind == "wet":
        dry = float(rng.uniform(0.55, 0.72))
    elif kind == "lean":
        raw = float(rng.uniform(0.70, 0.84))
    return raw, calc, dry, mix


def _qc(family, kind, rng):
    spec = FAMILIES[family]
    metal = spec["metal"] * float(rng.uniform(0.97, 1.03))
    bet = spec["bet"] * float(rng.uniform(0.94, 1.08))
    crush = float(rng.uniform(spec["crush_min"] * 1.25, spec["crush_max"] * 0.82))
    moisture = float(rng.uniform(0.25, 0.75))
    d50 = float(rng.uniform(spec["d50_min"] * 1.08, spec["d50_max"] * 0.92))
    pore = float(rng.uniform(spec["pore_min"] * 1.08, spec["pore_max"] * 0.92))
    if kind == "oversinter":
        bet = spec["bet_min"] * float(rng.uniform(0.50, 0.78))
    elif kind == "lean":
        metal = spec["metal_min"] * float(rng.uniform(0.72, 0.90))
    elif kind == "wet":
        moisture = spec["moisture_max"] * float(rng.uniform(1.8, 2.6))
    elif kind == "planted":
        crush = spec["crush_min"] * float(rng.uniform(0.42, 0.70))
    return metal, bet, crush, moisture, d50, pore


def _lab_true(kind, raw, calc, dry):
    """فعالیت تازه تابع شرایط ساخت است، نه فقط برچسب کلاس."""
    if kind == "oversinter":
        return 0.86 - 0.22 * calc
    if kind == "lean":
        return 0.22 + 0.48 * raw
    if kind == "wet":
        return 0.70 + 0.22 * dry
    return 0.58 + 0.34 * raw - 0.10 * (calc - 1.0) + 0.04 * (dry - 1.0)


def _operating(family, kind, rng):
    t_rel, p_rel, ratio_rel = 1.0, 1.0, 1.02
    poison, metals = 0.25, 0.20
    if kind == "nominal":
        t_rel = float(rng.uniform(0.99, 1.02))
        p_rel = float(rng.uniform(0.98, 1.03))
        ratio_rel = float(rng.uniform(1.00, 1.08))
        poison = float(rng.uniform(0.05, 0.45))
        metals = float(rng.uniform(0.05, 0.40))
    elif kind == "sulfur":
        poison = float(rng.uniform(3.2, 7.5))
        t_rel = float(rng.uniform(0.99, 1.02))
        ratio_rel = float(rng.uniform(1.00, 1.06))
    elif kind == "metals":
        metals = float(rng.uniform(4.0, 9.0))
        t_rel = float(rng.uniform(0.99, 1.02))
        ratio_rel = float(rng.uniform(1.00, 1.06))
    elif kind == "coke":
        ratio_rel = float(rng.uniform(0.62, 0.78))
        t_rel = float(rng.uniform(0.99, 1.02))
    elif kind == "sinter":
        t_rel = float(rng.uniform(1.11, 1.16))
        ratio_rel = float(rng.uniform(1.00, 1.06))
    else:
        raise KeyError(kind)
    return t_rel, p_rel, ratio_rel, poison, metals


def generate(seed):
    rng = np.random.default_rng(seed)
    other_suppliers = [item for item in SUPPLIERS if item != PLANTED_SUPPLIER]
    batches = []
    charges = []
    serial = 0
    for campaign in range(N_CAMPAIGNS):
        test = campaign >= TEST_FROM
        plan = []
        for family in FAMILIES_ORDER:
            ops_labels = _ops_quota(family, test)
            rng.shuffle(ops_labels)
            for ops in ops_labels:
                plan.append((family, ops))
        rng.shuffle(plan)
        mfg_labels = _mfg_quota(test)
        rng.shuffle(mfg_labels)
        made = []
        for (family, ops), mfg in zip(plan, mfg_labels):
            serial += 1
            spec = FAMILIES[family]
            raw, calc, dry, mix = _synthesis(mfg, rng)
            metal, bet, crush, moisture, d50, pore = _qc(family, mfg, rng)
            flags = spec_flags(family, metal, bet, crush, moisture, d50, pore)
            lab_true = _lab_true(mfg, raw, calc, dry)
            lab = _clip_noise(lab_true, 0.004, rng, 0.04, 0.98)
            lab_sel = _clip_noise(selectivity_of(family, 1.0, 1.02), 0.006, rng, 0.40, 0.99)
            supplier = PLANTED_SUPPLIER if mfg == "planted" else other_suppliers[int(rng.integers(0, len(other_suppliers)))]
            plant = plants_for(family)[int(rng.integers(0, len(plants_for(family))))]
            batch_id = f"B-{campaign:02d}-{serial:04d}"
            batch = {
                "id": batch_id,
                "campaign": campaign,
                "test": test,
                "family": family,
                "supplier": supplier,
                "kind_mfg": mfg,
                "plant_id": plant[0],
                "plant_fa": plant[1],
                "raw_metal_rel": raw,
                "calcination_rel": calc,
                "dry_rel": dry,
                "mix_rel": mix,
                "metal": metal,
                "bet": bet,
                "crush": crush,
                "moisture": moisture,
                "d50": d50,
                "pore": pore,
                "metal_rel": metal / spec["metal"],
                "bet_rel": bet / spec["bet"],
                "crush_rel": crush / ((spec["crush_min"] + spec["crush_max"]) / 2),
                "fail_reasons": flags,
                "spec_fail": bool(flags),
                "lab_true": lab_true,
                "lab_activity": lab,
                "lab_selectivity": lab_sel,
            }
            made.append(batch)
            t_rel, p_rel, ratio_rel, poison, metals = _operating(family, ops, rng)
            clean360, k = activity_at(lab_true, family, t_rel, p_rel, ratio_rel, poison, metals, 360)
            snapshots = []
            observed = None
            for tos in SNAPSHOTS:
                clean, _ = activity_at(lab_true, family, t_rel, p_rel, ratio_rel, poison, metals, tos)
                sel_clean = selectivity_of(family, t_rel, ratio_rel)
                activity = _clip_noise(clean, 0.008, rng, 0.04, 0.99)
                selectivity = _clip_noise(sel_clean, 0.008, rng, 0.40, 0.99)
                snap = {
                    "tos": tos,
                    "activity": activity,
                    "selectivity": selectivity,
                    "test": test,
                }
                snapshots.append(snap)
                if tos == DECISION_TOS:
                    observed = snap
            temperature = t_rel * spec["t_nom"]
            pressure = p_rel * spec["p_nom"]
            ratio = ratio_rel * spec["ratio_nom"]
            charge = {
                "id": f"C-{campaign:02d}-{serial:04d}",
                "batch_id": batch_id,
                "campaign": campaign,
                "test": test,
                "family": family,
                "supplier": supplier,
                "kind_ops": ops,
                "plant_id": plant[0],
                "plant_fa": plant[1],
                "t_rel": t_rel,
                "p_rel": p_rel,
                "ratio_rel": ratio_rel,
                "temperature": temperature,
                "pressure": pressure,
                "ratio": ratio,
                "poison": poison,
                "metals": metals,
                "tos": DECISION_TOS,
                "activity": observed["activity"],
                "selectivity": observed["selectivity"],
                "yield": observed["activity"] * observed["selectivity"],
                "k": k,
                "rul": remaining_life(k, DECISION_TOS),
                "fast": bool(clean360 < 0.75 * lab_true),
                "reversible": ops == "coke",
                "lab_activity": lab,
                "lab_true": lab_true,
                "lab_selectivity": lab_sel,
                "bet_rel": batch["bet_rel"],
                "metal_rel": batch["metal_rel"],
                "crush_rel": batch["crush_rel"],
                "moisture": moisture,
                "raw_metal_rel": raw,
                "calcination_rel": calc,
                "dry_rel": dry,
                "mix_rel": mix,
                "spec_fail": batch["spec_fail"],
                "snapshots": snapshots,
            }
            charges.append(charge)
            batches.append(batch)
        goods = [item for item in made if item["kind_mfg"] == "good"]
        rng.shuffle(goods)
        keep = 3 if test else 4
        for item in goods[:keep]:
            item["supplier"] = PLANTED_SUPPLIER
            for charge in charges:
                if charge["batch_id"] == item["id"]:
                    charge["supplier"] = PLANTED_SUPPLIER
    return batches, charges
