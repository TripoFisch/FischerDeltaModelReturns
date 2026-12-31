"""Conflicting columns remain ineligible even with cosmetic formatting differences."""
import unittest
from duplicate_columns import audit


class Columns(unittest.TestCase):
    def trial(self,a,b):
        return audit(iter([["GMT","VNSC1","VNSC1"],["","QINE","QINE"],["2026-12-31 00:00:00",a,b]]),0)

    def test_identity(self):
        stats,values=self.trial("1.5","1.50")
        self.assertTrue(stats["coherent"])
        self.assertEqual(len(values),1)

    def test_partial_and_conflict(self):
        for a,b in (("1",""),("",""),("0.99","1")):
            stats,values=self.trial(a,b)
            self.assertFalse(stats["coherent"])
            self.assertFalse(values)
        stats,values=audit(iter([["GMT","X"],["","QINE"],["2026-12-31 00:00:00","1"]]),0)
        self.assertFalse(stats["coherent"])

    def test_bad_grid(self):
        with self.assertRaises(ValueError):
            audit(iter([["GMT","VNSC1","VNSC1"],["","QINE","QINE"],["2026-12-31 00:05:00","1","1"]]),0)


if __name__=="__main__":
    unittest.main()
