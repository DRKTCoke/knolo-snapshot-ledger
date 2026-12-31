"""Validate local JSON traces which implement Snapshot Ledger's example contract."""
import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from audit import Page, Row, audit

MAX_BYTES = 4 * 1024 * 1024
RULE = {
    "missing snapshot": "snapshot-fence",
    "mixed snapshot": "snapshot-fence",
    "inconsistent total": "snapshot-fence",
    "requested cursor mismatch": "cursor-cycle",
    "invalid continuation": "cursor-cycle",
    "cursor cycle": "cursor-cycle",
    "invalid opaque identifier": "duplicate-conflict",
    "duplicate identifier": "duplicate-conflict",
    "conflicting duplicate": "duplicate-conflict",
    "missing or failed response": "partial-completion",
    "page budget exceeded": "partial-completion",
    "response after terminal": "partial-completion",
    "no terminal response": "partial-completion",
    "invalid total": "partial-completion",
    "more records than advertised": "partial-completion",
    "terminal count mismatch": "partial-completion",
    "terminal snapshot verified": "partial-completion",
}

def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("duplicate JSON key")
        obj[k] = v
    return obj

def nonfinite(_):
    raise ValueError("non-finite JSON number")

def fields(obj, keys, name):
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise ValueError(f"{name} has missing or unknown fields")

def text(value):
    return isinstance(value, str) and bool(value)

def cursor(value):
    return value is None or text(value)

def rows(value, where):
    if not isinstance(value, list):
        raise ValueError(f"{where} must be an array")
    result = []
    for r in value:
        fields(r, ("id", "version"), where)
        if not text(r["id"]) or type(r["version"]) is not int or r["version"] < 0:
            raise ValueError(f"{where} must have opaque string id and non-negative integer version")
        result.append(Row(r["id"], r["version"]))
    return tuple(result)

def load_trace(path):
    with open(path, "rb") as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("trace exceeds 4 MiB input limit")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique, parse_constant=nonfinite)
    fields(data, ("previous", "pages"), "trace")
    old = rows(data["previous"], "previous")
    if len({r.id for r in old}) != len(old):
        raise ValueError("previous export has duplicate IDs")
    if not isinstance(data["pages"], list):
        raise ValueError("pages must be an array")
    pages = []
    for p in data["pages"]:
        if p is None:  # explicit failed/missing response
            pages.append(None)
            continue
        fields(p, ("requested", "next", "snapshot", "total", "rows"), "page")
        if not cursor(p["requested"]) or not cursor(p["next"]):
            raise ValueError("page cursors must be null or non-empty strings")
        if not text(p["snapshot"]) or type(p["total"]) is not int or p["total"] < 0:
            raise ValueError("page snapshot and total are invalid")
        pages.append(Page(p["requested"],p["next"],p["snapshot"],p["total"],rows(p["rows"],"page.rows")))
    return old, pages

def run(path, max_pages=100):
    old, pages = load_trace(path)
    result = audit(pages, old, max_pages=max_pages)
    slug = RULE[result.reason]
    return {
        **asdict(result),
        "matching_rule": f"skills/{slug}/SKILL.md",
        "example_receipt": f"verification/{slug}.receipt.json",
        "receipt_scope": "Reference receipt verifies a synthetic rule lookup, not this input trace or its source.",
    }

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("trace", type=Path)
    p.add_argument("--max-pages", type=int, default=100)
    a = p.parse_args()
    try:
        result = run(a.trace, a.max_pages)
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        print(json.dumps({"status":"invalid-input","reason":str(exc)}))
        return 3
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0 if result["status"] == "complete" else 2

if __name__ == "__main__":
    sys.exit(main())
