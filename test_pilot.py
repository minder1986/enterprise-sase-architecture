import json
import unittest
from pilot import HEALTHY, HERE, comparison, gate, monthly


class MigrationTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads((HERE / "branches.json").read_text(encoding="utf-8"))

    def test_first_month_keeps_legacy_and_pays_install(self):
        first, second = monthly(self.plan)[:2]
        self.assertEqual(first["transition"], 50 * 1650 + 3 * (1250 + 1800))
        self.assertEqual((second["old"], second["new"]), (47, 3))

    def test_zero_overlap_cuts_over_on_day_one(self):
        self.plan["overlap_months"] = 0
        self.assertTrue(all(r["old"] + r["new"] == 50 for r in monthly(self.plan)))

    def test_whole_horizon_by_independent_site_months(self):
        site_months = 36*3 + 34*15 + 32*16 + 30*16
        result = comparison(monthly(self.plan))
        self.assertEqual(result["net"], site_months * 400 - 50 * (1650 + 1800))
        self.assertEqual(result["baseline"], 50 * 36 * 1650)

    def test_no_payback_with_higher_price(self):
        self.assertIsNone(comparison(monthly(self.plan, 400))["payback_month"])

    def test_break_even_must_survive_later_waves(self):
        rows = [dict(month=i, baseline=1, transition=1, net_to_date=n)
                for i, n in enumerate([1, -2, 0, 3, 4], 1)]
        self.assertEqual(comparison(rows)["payback_month"], 4)

    def test_validate_inventory_and_unique_months(self):
        for change in [{"MY": 2}, {"AU": True}, {"month": 3}, {"month": 0}, {"SG": -1}]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                monthly(self.plan | {"waves": [self.plan["waves"][0] | change, *self.plan["waves"][1:]]})

    def test_boundary_is_inclusive(self):
        self.assertEqual(gate(HEALTHY | {"failover_s": 5, "erp_p95_ms": 180})["decision"], "GO")

    def test_missing_and_malformed_are_unknown(self):
        for x in [None, True, -1, "3", float("nan")]:
            self.assertEqual(gate(HEALTHY | {"failover_s": x})["decision"], "HOLD")
        self.assertEqual(gate({})["decision"], "HOLD")

    def test_no_cost_saving_can_override_failure(self):
        for change in [{"dlp_block": False}, {"erp_p95_ms": 181}, {"failover_s": 5.1}]:
            decision = gate(HEALTHY | change | {"remote_mfa": None})
            self.assertEqual(decision["decision"], "ROLLBACK")
            self.assertEqual(decision["missing"], ["remote_mfa"])


if __name__ == "__main__":
    unittest.main()
