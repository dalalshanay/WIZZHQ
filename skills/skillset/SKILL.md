---
name: skillset
description: Load a WIZZHQ skillset on request with $skillset, or choose one for coding, frontend or research tasks when auto mode is active.
---

Keep the selection in this conversation only. Never change machine settings to switch tasks.

- `$skillset list` or a bare command runs `skillset_list` and shows names and uses without changing the mode.
- `$skillset <name>` calls `skillset_load(name)`. Pin it after a successful load until the user switches, chooses auto or turns it off. If a task follows the name, do it now.
- `$skillset auto` restores the default. Use the catalog descriptions to pick one set when the task benefits. Reuse it until the type of work changes. Skip trivial requests.
- `$skillset off` stops applying and requesting bundles. Keep basic communication preferences.

Apply relevant instructions without reciting them. Loading a bundle grants no tool permissions. On a failed manual load, report the issue and keep the previous choice. If WIZZHQ is unavailable, never claim a skillset loaded.
