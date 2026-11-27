import os
import tempfile
import unittest

from dr_check import model

EX = os.path.join(os.path.dirname(__file__), "..", "examples")


class TestLoad(unittest.TestCase):
    def _write(self, text):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as fh:
            fh.write(text)
        self.addCleanup(os.unlink, path)
        return path

    def test_load_ok(self):
        doc = model.load(os.path.join(EX, "dr_messy.json"))
        self.assertEqual(len(doc["systems"]), 4)

    def test_rejects_bad_json(self):
        with self.assertRaises(model.LoadError):
            model.load(self._write("{nope"))

    def test_rejects_missing_file(self):
        with self.assertRaises(model.LoadError):
            model.load("/no/such/file.json")

    def test_rejects_missing_section(self):
        with self.assertRaises(model.LoadError):
            model.load(self._write('{"primary_region": "x", "systems": []}'))

    def test_rejects_unknown_tier(self):
        bad = self._write(
            '{"primary_region": "a", "standby_region": "b",'
            ' "systems": [{"id": "s", "name": "s", "tier": "gold",'
            ' "standby_enabled": true, "backups": []}]}')
        with self.assertRaises(model.LoadError):
            model.load(bad)

    def test_rejects_backup_missing_field(self):
        bad = self._write(
            '{"primary_region": "a", "standby_region": "b",'
            ' "systems": [{"id": "s", "name": "s", "tier": "tier2",'
            ' "standby_enabled": false, "backups": [{"kind": "full"}]}]}')
        with self.assertRaises(model.LoadError):
            model.load(bad)

    def test_max_backup_age(self):
        self.assertEqual(model.max_backup_age("tier1"), 1)
        self.assertEqual(model.max_backup_age("tier3"), 30)


if __name__ == "__main__":
    unittest.main()
