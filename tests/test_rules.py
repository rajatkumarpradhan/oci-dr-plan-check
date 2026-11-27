import os
import unittest

from dr_check import model, rules

EX = os.path.join(os.path.dirname(__file__), "..", "examples")


class TestMessy(unittest.TestCase):
    def setUp(self):
        doc = model.load(os.path.join(EX, "dr_messy.json"))
        self.findings = rules.run_all(doc)

    def test_tier1_without_standby_is_critical(self):
        f = [x for x in self.findings if x.rule == "DRC001"]
        self.assertEqual(len(f), 1)
        self.assertIn("orders-db", f[0].message)

    def test_no_backups_is_high(self):
        f = [x for x in self.findings if x.rule == "DRC002"]
        self.assertEqual(len(f), 1)
        self.assertIn("internal-wiki", f[0].message)

    def test_no_cross_region_copy_is_high(self):
        f = [x for x in self.findings if x.rule == "DRC003"]
        self.assertEqual(len(f), 1)
        self.assertIn("orders-db", f[0].message)

    def test_stale_backups_flagged(self):
        f = [x for x in self.findings if x.rule == "DRC004"]
        self.assertEqual(len(f), 2)
        names = " ".join(x.message for x in f)
        self.assertIn("orders-db", names)
        self.assertIn("reporting-db", names)

    def test_untested_tier1_backup_flagged(self):
        f = [x for x in self.findings if x.rule == "DRC005"]
        self.assertEqual(len(f), 1)
        self.assertIn("orders-db", f[0].message)

    def test_healthy_tier1_not_flagged(self):
        self.assertFalse(any("payments-api" in f.message for f in self.findings))

    def test_sorted_critical_first(self):
        ranks = [rules.RANK[f.severity] for f in self.findings]
        self.assertEqual(ranks, sorted(ranks))

    def test_total_count(self):
        self.assertEqual(len(self.findings), 6)


class TestBoundaries(unittest.TestCase):
    def _doc(self, age_days, tier="tier2"):
        return {"primary_region": "a", "standby_region": "b",
                "systems": [{"id": "s", "name": "s", "tier": tier,
                             "standby_enabled": False,
                             "backups": [{"kind": "full", "region": "b",
                                          "age_days": age_days}]}]}

    def test_rpo_boundary_clean(self):
        self.assertEqual(rules.run_all(self._doc(7)), [])

    def test_rpo_one_day_over_flagged(self):
        f = rules.run_all(self._doc(8))
        self.assertEqual([x.rule for x in f], ["DRC004"])

    def test_tier3_no_backups_is_medium(self):
        doc = {"primary_region": "a", "standby_region": "b",
               "systems": [{"id": "s", "name": "s", "tier": "tier3",
                            "standby_enabled": False, "backups": []}]}
        f = rules.run_all(doc)
        self.assertEqual(f[0].severity, "MEDIUM")


class TestClean(unittest.TestCase):
    def test_clean_export_has_no_findings(self):
        doc = model.load(os.path.join(EX, "dr_clean.json"))
        self.assertEqual(rules.run_all(doc), [])


if __name__ == "__main__":
    unittest.main()
