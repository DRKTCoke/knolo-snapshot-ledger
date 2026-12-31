import unittest
from itertools import permutations
from audit import Row, Page, audit

A = Row("001", 3)
B = Row("1", 3)
C = Row("C", 1)
OLD = (Row("old", 1),)
def p(req, nxt, rows=(), snap="S1", total=3):
    return Page(req,nxt,snap,total,tuple(rows))

class Audit(unittest.TestCase):
    def check(self, pages, status, reason, **kw):
        r=audit(pages, OLD, **kw)
        self.assertEqual((r.status,r.reason),(status,reason))
        if status!="complete": self.assertEqual(r.committed, OLD)
        return r
    def test_partitions(self):
        for seq in permutations([A,B,C]):
            for cut in range(4):
                for empty in (False,True):
                    pages=[p(None,"A",seq[:cut])]
                    if empty: pages.append(p("A","B")); req="B"
                    else: req="A"
                    pages.append(p(req,None,seq[cut:]))
                    self.assertEqual(self.check(pages,"complete","terminal snapshot verified").committed,seq)
    def test_empty_snapshot(self):
        self.assertEqual(self.check([p(None,None,total=0)],"complete","terminal snapshot verified").committed,())
    def test_mixed(self):
        self.check([p(None,"A",[A]),p("A",None,[B,C],snap="S2")],"rejected","mixed snapshot")
    def test_cycle(self):
        self.check([p(None,"A",[A]),p("A","B"),p("B","A")],"rejected","cursor cycle")
    def test_cursor_mismatch(self):
        self.check([p(None,"A"),p("B",None)],"rejected","requested cursor mismatch")
    def test_conflict(self):
        self.check([p(None,"A",[A]),p("A",None,[Row("001",4)])],"rejected","conflicting duplicate")
    def test_duplicate(self):
        self.check([p(None,"A",[A]),p("A",None,[A])],"rejected","duplicate identifier")
    def test_partial(self):
        self.check([p(None,"A",[A])],"partial","no terminal response")
    def test_failure(self):
        self.check([p(None,"A",[A]),None],"partial","missing or failed response")
    def test_budget(self):
        self.check([p(None,"A",[A]),p("A","B",[B]),p("B",None,[C])],"partial","page budget exceeded",max_pages=2)
    def test_count(self):
        self.check([p(None,None,[A])],"rejected","terminal count mismatch")
    def test_overflow(self):
        self.check([p(None,None,[A,B],total=1)],"rejected","more records than advertised")
    def test_changed_total(self):
        self.check([p(None,"A",[A]),p("A",None,[B],total=2)],"rejected","inconsistent total")
    def test_after_terminal(self):
        self.check([p(None,None,[A,B,C]),p(None,None)],"rejected","response after terminal")
    def test_invalid(self):
        self.check([p(None,"")],"rejected","invalid continuation")

if __name__=="__main__": unittest.main()
