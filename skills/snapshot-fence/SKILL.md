---
name: snapshot-fence
description: Audit paginated export snapshots and generation fences.
---
# Snapshot fence
For a consistency-sensitive paginated export, demand a stable snapshot token across every page before reporting a complete result. An endpoint using offsets against a mutable collection can skip or duplicate records after deletion or insertion. Cursor pagination alone does not prove a snapshot guarantee either. The exact API must document the token's semantics; this synthetic protocol assumes an immutable generation identified by the token.

If page 1 reports generation S1 and page 2 reports S2, discard the staged export and restart from the beginning with a fresh token. Equal counts do not prove a complete export. Do not append results from a different generation to the staged dataset. If no snapshot guarantee is provided, report an observational scan, not a verified complete snapshot.

Synthetic example: page 1 contains A and B with generation S1. Page 2 contains C and D with generation S2. Even though four distinct IDs were observed, reject it as mixed generation; restarting after concurrent mutation is necessary.
