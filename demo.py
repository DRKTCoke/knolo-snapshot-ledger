"""Runnable comparison on original synthetic paginated-export cases."""
import argparse
import json
from dataclasses import asdict
from audit import Page, Row, audit

OLD = (Row("previous-export", 1),)
A, B, C = Row("001", 3), Row("1", 3), Row("C", 1)

def page(req, nxt, rows=(), snapshot="generation-A", total=3):
    return Page(req, nxt, snapshot, total, tuple(rows))

CASES = {
    "healthy": [page(None, "p2", [A]), page("p2", None, [B, C])],
    "mixed": [page(None, "p2", [A]), page("p2", None, [B, C], "generation-B")],
    "duplicate": [page(None, "p2", [A, B]), page("p2", None, [Row("001", 4), C])],
    "cycle": [page(None, "p2", [A]), page("p2", "p2", [B, C])],
    "partial": [page(None, "p2", [A, B, C]), None],
    "empty": [page(None, None, total=0)],
}

def compare(pages):
    # Deliberately naive baseline: last-write-wins unique-ID count equals total.
    # It ignores snapshot generation, terminal confirmation and cursor integrity.
    rows = {}
    expected = next((p.total for p in pages if p is not None), None)
    for p in pages:
        if p is not None:
            rows.update({r.id: r for r in p.rows})
    result = audit(pages, OLD)
    return {
        "pages": [asdict(p) if p is not None else None for p in pages],
        "unique_ids": len(rows),
        "advertised_total": expected,
        "naive_accepts": expected is not None and len(rows) == expected,
        "audit": asdict(result),
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["all", *CASES], nargs="?", default="all")
    parser.add_argument("--json", action="store_true", help="emit inspectable case data and decisions")
    args = parser.parse_args()
    cases = CASES if args.case == "all" else {args.case: CASES[args.case]}
    results = {name: compare(pages) for name, pages in cases.items()}
    if args.json:
        print(json.dumps(results, indent=2))
        return
    print(f"{'CASE':<12} {'IDs/TOTAL':<10} {'COUNT ONLY':<11} {'AUDIT':<10} RESULT")
    for name, r in results.items():
        a = r["audit"]
        ids = f"{r['unique_ids']}/{r['advertised_total']}"
        baseline = "ACCEPT" if r["naive_accepts"] else "HOLD"
        saved = "new export" if a["status"] == "complete" else "previous export retained"
        print(f"{name:<12} {ids:<10} {baseline:<11} {a['status'].upper():<10} {a['reason']}; {saved}")

if __name__ == "__main__":
    main()
