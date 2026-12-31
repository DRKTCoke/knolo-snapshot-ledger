# Snapshot Ledger: offline paginated-export audit

A paginated API can return the expected number of rows while mixing two different snapshots or hiding duplicate IDs. This standalone, synthetic demonstration separates an evidence-backed operational rule from independently checked input consistency.

The package contains four original, redistributable knowledge notes for snapshot generation, opaque cursors, strict unique IDs and staged completion. The included Python reference policy validates the **explicit contract** used by the example: immutable snapshot token, fixed total count, unique opaque row IDs and a null terminal cursor. It does not claim that every API offers these semantics or that matching counts establish source truth. The last committed synthetic export is retained on all rejection or partial outcomes.

## Run locally

Python 3.10+, Node.js 20+ and npm are required. Install pinned dependencies once:

```sh
npm ci --ignore-scripts --no-fund --no-audit
python -B -m unittest -v
python -B replay.py --out verification-rebuilt
```

The 15 test methods include 48 permutations/partition and empty-page variants, as well as mixed snapshots, repeated cursors, conflicting or repeated identifiers, partial failures, count mismatches and bounded page scans. The Python sequence model is not a live API client and doesn't write or alter a production export.

The replay uses a fresh temporary home, copies the shareable skills-only image and policy, mounts it through the documented local stdio MCP server, searches each note, retrieves and checks the expected heading, exports redacted synthetic query receipts, and verifies and cites each using the official pinned CLI. It rejects a changed image. No model call, Hub login, private memory or transcripts are involved. Redaction omits caller information, not query text; all queries here are synthetic.

Saved pin and all four verification/citation outputs are in `verification/verification.json`. The receipt's integrity and retrieval replay do not prove the note's operational claim; `audit.py` and `test_audit.py` check the separate synthetic protocol behaviors. Review the documented actual API contract before applying these notes.

Upstream workflow references: [pack share/mount](https://github.com/HiveForensics-AI/knolo-core/blob/978831c6cb32f3da5c7cd81d7ba4c0d2cb44da7b/docs/guides/pack-share-mount.md) and [portable receipt bundle](https://github.com/HiveForensics-AI/knolo-core/blob/978831c6cb32f3da5c7cd81d7ba4c0d2cb44da7b/docs/guides/receipt-bundle.md). The notes, example and test code were created with OpenAI assistance using only synthetic data. Knolo is a separately licensed dependency; no claim of upstream authorship or affiliation.
