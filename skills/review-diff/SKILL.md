---
name: review-diff
description: Review a patch for concrete regressions and missing verification.
---

Compare each changed branch with its old behavior. Follow a real caller through success, failure and retry. Check whether updates leave persistent state half changed.

Report only findings with a trigger, consequence and location. Order by impact. For uncertain findings give the smallest reproduction. If nothing is wrong, identify the remaining test gap briefly.
