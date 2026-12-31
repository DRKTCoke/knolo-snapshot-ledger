---
name: cursor-cycle
description: Detect cyclic cursor chains and stalled continuation.
---
# Cursor cycle
An opaque continuation cursor is a protocol value, not a number to increment or decode. A reader should match each response to the cursor it actually requested. Track already consumed request cursors in the current generation; refuse a continuation that refers to one already consumed. Do not equate an empty page with end-of-stream: legitimate empty filtered pages may carry a new continuation. The explicit null continuation is the terminal signal in this synthetic protocol.

A bounded page count protects against an endless sequence of distinct cursors. A cutoff is partial, not completion. A repeated cursor, mismatched requested cursor, or request after a terminal response is a protocol defect and must not silently become a successful export.

Synthetic cycle A -> B -> A must terminate in a rejection, even when all records happen to be distinct.
