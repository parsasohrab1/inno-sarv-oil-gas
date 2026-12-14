"""آزمون فیزیک حرارت ورودی، نبود نشت برچسب، و دروازه‌های TRL 5."""

from __future__ import annotations

import unittest

from wdqp.domain import NOMINAL, heat_input, hi_envelope, in_wps
from wdqp.engine import attach_predictions, evaluate, feature_vector, fit_model
from wdqp.protocol import GATES
from wdqp.simulator import generate


class HeatAndLeakageTests(unittest.TestCase):
    def test_heat_input_formula(self):
        self.assertAlmostEqual(heat_input(24, 150, 100), 2.16)

    def test_features_ignore_ndt_label(self):
        row = generate(3)[0]
        twin = dict(row)
        twin["defect"] = not row["defect"]
        twin["defect_type"] = "crack" if row["defect_type"] != "crack" else "porosity"
        self.assertEqual(feature_vector(row), feature_vector(twin))

    def test_nominal_electrical_is_inside_wps_when_preheat_met(self):
        row = {
            "process": "GMAW",
            "material": "SA-516-70",
            "current": NOMINAL["GMAW"]["I"],
            "voltage": NOMINAL["GMAW"]["V"],
            "speed": NOMINAL["GMAW"]["S"],
            "preheat": 120,
            "pwht": False,
        }
        self.assertTrue(in_wps(row))
        row["current"] = NOMINAL["GMAW"]["I"] * 1.4
        self.assertFalse(in_wps(row))

    def test_planted_welder_exists(self):
        rows = [r for r in generate(5) if r["welder_id"] == "W-07" and r["position"] == "6G" and r["in_wps"]]
        self.assertGreaterEqual(len(rows), 8)
        rate = sum(r["defect_type"] == "lack_of_fusion" for r in rows) / len(rows)
        self.assertGreater(rate, 0.45)


class Trl5GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = generate(14)
        cls.model = fit_model(cls.records)
        attach_predictions(cls.model, cls.records)
        cls.report = evaluate(cls.model, cls.records)

    def test_all_gates(self):
        failed = []
        for key, mode in GATES:
            gate = self.report["gates"][key]
            if not gate["passed"]:
                failed.append(f"{key}={gate['value']} mode={mode} bar={gate['threshold']}")
        self.assertFalse(failed, "دروازه‌های بازمانده: " + " | ".join(failed))

    def test_optimizer_stays_in_envelope(self):
        for example in self.report["optimizer_examples"]:
            lo, hi = hi_envelope(example["thickness"])
            self.assertGreaterEqual(example["best_hi"] + 1e-6, lo)
            self.assertLessEqual(example["best_hi"] - 1e-6, hi)

    def test_train_and_test_are_split_by_campaign(self):
        self.assertTrue(all(not r["is_test"] for r in self.records if r["campaign"] < 8))
        self.assertTrue(all(r["is_test"] for r in self.records if r["campaign"] >= 8))
        self.assertGreater(self.report["test_passes"], 100)
        self.assertGreater(self.report["train_passes"], self.report["test_passes"])


if __name__ == "__main__":
    unittest.main()
