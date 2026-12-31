# Snapshot Ledger: offline paginated-export audit

A paginated API can return the expected number of rows while mixing two different snapshots or hiding duplicate IDs. This standalone, synthetic demonstration separates an evidence-backed operational rule from independently checked input consistency.

The package contains four original, redistributable knowledge notes for snapshot generation, opaque cursors, strict unique IDs and staged completion. The included Python reference policy validates the **explicit contract** used by the example: immutable snapshot token, fixed total count, unique opaque row IDs and a null terminal cursor. It does not claim that every API offers these semantics or that matching counts establish source truth. The last committed synthetic export is retained on all rejection or partial outcomes.

## 10-second demo

![Two pages pass count-only validation but contain different snapshot generations. Snapshot Ledger rejects the mixed trace and retains the prior export.](docs/mixed-generation.svg)

The figure uses the actual synthetic `mixed` case and its policy output.
The rule-lookup receipt and the input-audit decision certify different things.

A simple count-and-deduplicate check can accept all four broken exports, even
though all four return the advertised three distinct IDs. Snapshot Ledger
holds the previous committed export instead. No npm install is needed for this
synthetic demo (Python 3.10+ only):

```sh
python -B demo.py all
python -B demo.py mixed --json
```

| Case | Unique IDs / total | Count-only baseline | Snapshot Ledger |
| --- | --- | --- | --- |
| Healthy | 3/3 | ACCEPT | COMPLETE |
| Mixed generation | 3/3 | ACCEPT | REJECTED |
| Conflicting duplicate | 3/3 | ACCEPT | REJECTED |
| Cyclic continuation | 3/3 | ACCEPT | REJECTED |
| Failed final page | 3/3 | ACCEPT | PARTIAL |
| Empty terminal snapshot | 0/0 | ACCEPT | COMPLETE |

The comparison runs the original Python policy against actual synthetic
page traces rather than hard-coding the displayed decisions. In JSON mode
the input trace, baseline outcome, audit reason and committed rows are visible.
The deliberately incomplete baseline checks only last-write-wins distinct-ID
count; it is not a claim about all real API clients.

## Use the checker from an agent or CI

For an API that actually provides the documented immutable snapshot token,
a fixed count, opaque continuation cursors, and unique IDs, export the
observed page trace into the small JSON contract illustrated in
[`examples/healthy.json`](examples/healthy.json). This is an adapter format,
not a promise that arbitrary APIs support snapshot consistency. The top-level
fields are `previous` (array of old rows) and `pages` (ordered responses).
Each page has `requested`, `next`, `snapshot`, `total`, and `rows`;
a null page means a missing/failed response. Rows have a nonempty string
`id` and a non-negative integer `version`. A null cursor is the start or
terminal cursor, as appropriate.

```sh
python -B check_trace.py examples/healthy.json
python -B check_trace.py examples/mixed.json
```

For a trace audit, the CLI prints a JSON verdict. It never overwrites input,
makes network calls, or publishes a result. Stage the full business payload
separately while constructing its matching ID/version trace. Publish that
staged payload atomically only after **both** exit **0** and a valid JSON
verdict with `"status": "complete"` from the same trace. The `committed`
array is only an ID/version projection, not a replacement for your full
business payload. On any other result, including missing or malformed
verdicts, retain the last good payload.

| Command result | Caller action |
| --- | --- |
| Exit 0 and valid `complete` verdict | Publish matching staged payload |
| Exit 2 with `partial` or `rejected` | Retain last good payload |
| Exit 3, invalid input | Retain last good payload |
| Help (exit 0), bad CLI arguments (exit 2), or no valid verdict | Retain last good payload |

The trace input is bounded to 4 MiB; strict JSON schema validation refuses
unknown/duplicate fields and malformed data. By default the audit examines
at most 100 pages, configurable with `--max-pages`.

The output names a relevant knowledge note and its stored example receipt.
The **example receipt attests a synthetic retrieval from the pinned image**,
not the newly loaded trace. For a fresh retrieval, use the official local
MCP workflow in the next section. Never present a reference receipt as
proof of an arbitrary input or an upstream API's data completeness.

## Run locally

Python 3.10+, Node.js 20+ and npm are required. Install pinned dependencies once:

```sh
npm ci --ignore-scripts --no-fund --no-audit
python -B -m unittest -v
python -B replay.py --out verification-rebuilt
```

The 20 test methods include the original 48 permutation/partition and empty-page variants, four concrete count-only false positives, valid and empty snapshots, and 4,800 bounded two-page traces checked against an independent closed-form acceptance oracle. The oracle checks both the acceptance decision and preservation of the previous committed export on every non-complete case. The new CLI tests execute the actual command on all six cases, malformed JSON/schema inputs and input/page limits, and check that files remain untouched. These are synthetic bounded tests, not production certification. The Python sequence model is not a live API client and doesn't write or alter a production export.

The replay uses a fresh temporary home, copies the shareable skills-only image and policy, mounts it through the documented local stdio MCP server, searches each note, retrieves and checks the expected heading, exports redacted synthetic query receipts, and verifies and cites each using the official pinned CLI. It rejects a changed image. No model call, Hub login, private memory or transcripts are involved. Redaction omits caller information, not query text; all queries here are synthetic.

Saved pin and all four verification/citation outputs are in `verification/verification.json`. The receipt's integrity and retrieval replay do not prove the note's operational claim; `audit.py` and `test_audit.py` check the separate synthetic protocol behaviors. Review the documented actual API contract before applying these notes.

Upstream workflow references: [pack share/mount](https://github.com/HiveForensics-AI/knolo-core/blob/978831c6cb32f3da5c7cd81d7ba4c0d2cb44da7b/docs/guides/pack-share-mount.md) and [portable receipt bundle](https://github.com/HiveForensics-AI/knolo-core/blob/978831c6cb32f3da5c7cd81d7ba4c0d2cb44da7b/docs/guides/receipt-bundle.md). The notes, example and test code were created with OpenAI assistance using only synthetic data. Knolo is a separately licensed dependency; no claim of upstream authorship or affiliation.
