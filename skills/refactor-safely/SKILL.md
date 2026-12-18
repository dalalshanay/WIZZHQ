---
name: refactor-safely
description: Change structure while preserving existing callers and behavior.
---

List the observable contract at the boundary being moved, including errors, ordering and side effects. Capture an example for each behavior the move could change.

Migrate one caller end to end first. Recheck references including configuration and generated entry points before deleting a path. Keep compatibility only where a live caller needs it. Separate intentional behavior changes from the move.
