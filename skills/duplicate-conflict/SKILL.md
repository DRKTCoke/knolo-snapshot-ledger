---
name: duplicate-conflict
description: Audit repeated records in a paginated snapshot without hiding conflicts.
---
# Duplicate conflict
For a stable-snapshot export whose identifiers must be unique, use opaque IDs as strings; never normalize leading zeroes or replace identifiers with numeric values. A repeated ID with identical contents can be deduplicated for diagnostics but still violates the strict unique-ID contract of this protocol. A repeated ID with different content is an explicit conflict: never silently keep the first or last record.

The source may legitimately provide a multiset rather than unique records; in that case a different documented business key or a multiplicity-preserving algorithm is required. Do not silently apply this sample's strict semantics to other APIs.

Synthetic example: ID "001" with version 3 and ID "1" with version 3 are distinct. Two different rows for "001" in one snapshot require rejection.
