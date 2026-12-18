---
name: trace-code
description: Locate the boundary responsible for a bug or a requested behavior change.
---

Trace one concrete input from its entry point to the first incorrect state. Compare it with a working input and check serialization, defaults and error handling on each side of the suspect boundary.

Use a focused test or a temporary, redacted observation to distinguish competing causes. Remove instrumentation. Fix the first violated invariant and verify downstream behavior.
