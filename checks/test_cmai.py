"""فیزیک افت، مرز ویژگی‌ها، و دروازه‌های شبیه‌سازی CatalystMind."""

import os
import unittest

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "8")

import numpy as np

from cmai.domain import best_action, decay_k, in_envelope
from cmai.engine import CatalystMind, attach, evaluate, feature_synth
from cmai.simulator import TEST_FROM, generate


class PhysicsTests(unittest.TestCase):
    def test_sulfur_threshold_is_sharp(self):
        low = decay_k("H2-SR", poison=1.5, metals=0.2, t_rel=1.0, ratio_rel=1.02)
        high = decay_k("H2-SR", poison=4.0, metals=0.2, t_rel=1.0, ratio_rel=1.02)
        self.assertLess(low, 0.0003)
        self.assertGreater(high, 0.002)

    def test_envelope_rejects_low_ratio(self):
        self.assertTrue(in_envelope(1.0, 1.0, 1.02))
        self.assertFalse(in_envelope(1.0, 1.0, 0.70))

    def test_archetype_actions(self):
        self.assertEqual(best_action(0.91, 0.00012, False)[0], "continue")
        self.assertEqual(best_action(0.91, 0.0026, True)[0], "regen")
        self.assertEqual(best_action(0.91, 0.0036, False)[0], "replace")
        self.assertEqual(best_action(0.58, 0.00012, False)[0], "replace")

    def test_synth_features_ignore_measured_qc(self):
        row = {
            "raw_metal_rel": 1.0,
            "calcination_rel": 1.0,
            "dry_rel": 1.0,
            "mix_rel": 1.0,
            "family": "H2-SR",
            "supplier": "S-01",
            "bet": 20,
            "metal": 15,
            "crush": 140,
            "lab_activity": 0.9,
            "activity": 0.9,
        }
        other = dict(row, bet=1, metal=1, crush=1, lab_activity=0.1, activity=0.1)
        self.assertTrue(np.allclose(feature_synth(row), feature_synth(other)))


class SimulationGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.batches, cls.charges = generate(14)
        cls.model = CatalystMind(14).fit(cls.batches, cls.charges)
        attach(cls.model, cls.batches, cls.charges)
        cls.report = evaluate(cls.model, cls.batches, cls.charges)

    def test_campaign_split(self):
        self.assertTrue(all(row["campaign"] >= TEST_FROM for row in self.batches if row["test"]))
        self.assertTrue(all(row["campaign"] < TEST_FROM for row in self.batches if not row["test"]))

    def test_planted_crush_support(self):
        rows = [
            row for row in self.batches
            if row["test"] and row["supplier"] == "S-07" and "crush" in row["fail_reasons"]
        ]
        self.assertGreaterEqual(len(rows), 8)
        self.assertGreater(np.mean(["crush" in row["fail_reasons"] for row in rows]), 0.9)

    def test_all_gates(self):
        failed = [gate["key"] for gate in self.report["gates"] if not gate["passed"]]
        self.assertEqual(failed, [], msg=self.report["metrics"])

    def test_meoh_hot_selectivity_moves(self):
        meoh = next(row for row in self.charges if row["test"] and row["family"] == "MEOH" and row["kind_ops"] == "nominal")
        cool = dict(meoh, t_rel=1.0, tos=120)
        hot = dict(meoh, t_rel=1.12, tos=120)
        _, sel_cool = self.model.predict_perf(cool)
        _, sel_hot = self.model.predict_perf(hot)
        self.assertLess(sel_hot, sel_cool - 0.15)


if __name__ == "__main__":
    unittest.main()
