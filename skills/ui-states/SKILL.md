---
name: ui-states
description: Design transitions for data-driven or interactive components.
---

Walk through initial load, empty data, partial success, failure, retry and completion. Include only reachable states. Distinguish empty results from a failed request.

Keep user input on failure. Block duplicate submissions while pending and ensure late responses cannot replace newer results. Test retry with a delayed response arriving out of order.
