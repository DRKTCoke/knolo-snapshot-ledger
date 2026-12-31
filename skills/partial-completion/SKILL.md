---
name: partial-completion
description: Distinguish a completed paginated snapshot from staged partial data.
---
# Partial completion
Stage results separately from the last committed successful export. A response error, truncated response, timeout, missing terminal marker, or exceeded page budget means the scan is incomplete. Do not publish partial data as the new authoritative export. An explicitly terminal null cursor and matching advertised distinct record count (when present) are necessary for this synthetic protocol. They do not independently prove truth or that a hostile service returned every record.

Use an atomic replacement or single database transaction for final publication; a retry must not publish an incomplete snapshot or append to an already published generation. On failure keep the previous successful output intact. A caller may still inspect a clearly labeled diagnostic partial result.

Synthetic example: two rows were expected but only one row arrived before a timeout. Preserve the last successful export and report partial rather than empty or complete.
