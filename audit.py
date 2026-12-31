"""Offline deterministic synthetic protocol audit; not a live API client."""
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Row:
    id: str
    version: int

@dataclass(frozen=True)
class Page:
    requested: Optional[str]
    next: Optional[str]
    snapshot: str
    total: int
    rows: tuple[Row, ...]

@dataclass(frozen=True)
class Result:
    status: str
    reason: str
    committed: tuple[Row, ...]

def audit(pages, previous=(), max_pages=100):
    if type(max_pages) is not int or max_pages < 1:
        raise ValueError("max_pages must be a positive integer")
    old = tuple(previous)
    seen_cursors = set()
    rows = {}
    expected = None
    snapshot = total = None
    terminal = False
    def reject(reason):
        return Result("rejected", reason, old)
    def partial(reason):
        return Result("partial", reason, old)
    for index, page in enumerate(pages):
        if index >= max_pages:
            return partial("page budget exceeded")
        if terminal:
            return reject("response after terminal")
        if not isinstance(page, Page):
            return partial("missing or failed response")
        if page.requested != expected:
            return reject("requested cursor mismatch")
        if not isinstance(page.snapshot, str) or not page.snapshot:
            return reject("missing snapshot")
        if type(page.total) is not int or page.total < 0:
            return reject("invalid total")
        if index == 0:
            snapshot, total = page.snapshot, page.total
        elif page.snapshot != snapshot:
            return reject("mixed snapshot")
        elif page.total != total:
            return reject("inconsistent total")
        seen_cursors.add(expected)
        for row in page.rows:
            if not isinstance(row, Row) or not isinstance(row.id, str) or not row.id:
                return reject("invalid opaque identifier")
            if row.id in rows:
                return reject("duplicate identifier" if rows[row.id] == row else "conflicting duplicate")
            rows[row.id] = row
        if len(rows) > total:
            return reject("more records than advertised")
        if page.next is None:
            terminal = True
        elif not isinstance(page.next, str) or not page.next:
            return reject("invalid continuation")
        elif page.next in seen_cursors:
            return reject("cursor cycle")
        expected = page.next
    if not terminal:
        return partial("no terminal response")
    if len(rows) != total:
        return reject("terminal count mismatch")
    return Result("complete", "terminal snapshot verified", tuple(rows.values()))
