"""Executable counterexamples and a separate finite-domain acceptance oracle."""
import unittest
from itertools import product
from audit import Page, Row, audit
from demo import CASES, OLD, compare

class DemoTests(unittest.TestCase):
    def test_counterexamples(self):
        for name in ("mixed", "duplicate", "cycle", "partial"):
            with self.subTest(name=name):
                r = compare(CASES[name])
                self.assertTrue(r["naive_accepts"])
                self.assertNotEqual(r["audit"]["status"], "complete")
                self.assertEqual(r["audit"]["committed"], ({"id":"previous-export","version":1},))

    def test_valid_exports(self):
        for name in ("healthy", "empty"):
            with self.subTest(name=name):
                r = compare(CASES[name])
                self.assertTrue(r["naive_accepts"])
                self.assertEqual(r["audit"]["status"], "complete")

    def test_finite_domain_oracle(self):
        # Enumerate all ordered 2-page traces from a bounded model.
        # The oracle is a closed-form proposition for this exact 2-page
        # domain; it does not call the audited algorithm or copy its loop.
        subset = [(), (Row("a",1),), (Row("b",1),), (Row("a",1),Row("b",1))]
        cases = 0
        for first, second, total1, total2, same, cursor, terminal in product(
            subset, subset, range(5), range(5), (False,True), ("p","wrong"), (None,"p","q")
        ):
            pages = [Page(None,"p","A",total1,first),
                     Page(cursor,terminal,"A" if same else "B",total2,second)]
            ids = [r.id for r in first + second]
            complete = (same and cursor == "p" and terminal is None
                        and len(set(ids)) == len(ids) == total1 == total2)
            r = audit(pages, OLD)
            self.assertEqual(r.status == "complete", complete, pages)
            self.assertEqual(r.committed, first+second if complete else OLD, pages)
            cases += 1
        self.assertEqual(cases, 4800)

if __name__ == "__main__":
    unittest.main()
