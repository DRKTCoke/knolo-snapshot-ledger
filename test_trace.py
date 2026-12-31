import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from dataclasses import asdict
from demo import CASES, OLD

ROOT = Path(__file__).resolve().parent

class TraceTests(unittest.TestCase):
    def check(self, src, exit_code, *args):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"trace.json"
            path.write_bytes(src)
            proc = subprocess.run([sys.executable,"-B",str(ROOT/"check_trace.py"),str(path),*args],
                                  capture_output=True, check=False, text=True)
            self.assertEqual(proc.returncode, exit_code, proc.stderr + proc.stdout)
            self.assertEqual(path.read_bytes(),src)
            self.assertEqual(list(Path(tmp).iterdir()),[path])
            return json.loads(proc.stdout)

    def test_all_cases(self):
        for name, pages in CASES.items():
            with self.subTest(name=name):
                complete = name in ("healthy","empty")
                b = json.dumps({"previous":[asdict(r) for r in OLD],
                    "pages":[asdict(p) if p else None for p in pages]}).encode()
                r = self.check(b,0 if complete else 2)
                self.assertEqual(r["status"]=="complete",complete)
                self.assertEqual(r["committed"], [asdict(x) for x in OLD] if not complete else
                                 [asdict(x) for p in pages for x in p.rows])
                self.assertTrue((ROOT/r["matching_rule"]).is_file())
                self.assertTrue((ROOT/r["example_receipt"]).is_file())
                self.assertIn("not this input trace",r["receipt_scope"])

    def test_limits_and_malformed(self):
        b = (ROOT/"examples/healthy.json").read_bytes()
        r = self.check(b,2,"--max-pages","1")
        self.assertEqual(r["reason"],"page budget exceeded")
        for bad in (b'{"previous":[],"pages":[],"pages":[]}',
                    b'{"previous":[],"pages":[NaN]}',
                    b'{"previous":[],"pages":[{}]}',
                    b'{"previous":[{"id":"a","version":true}],"pages":[]}',
                    b'{"previous":[{"id":"a","version":1},{"id":"a","version":2}],"pages":[]}',
                    b' '*(4*1024*1024+1),b'\xff'):
            with self.subTest(size=len(bad)):
                result=self.check(bad,3)
                self.assertEqual(result["status"],"invalid-input")
                self.assertNotIn("committed",result)
        self.check(b,3,"--max-pages","0")

if __name__ == "__main__":
    unittest.main()
