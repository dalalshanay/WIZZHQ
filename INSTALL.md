# Set up WIZZHQ v2 in chat

Open a clone of the `v2` branch in T3 Code. Try “Follow INSTALL.md to set up WIZZHQ for this project. I build dashboards and prefer short answers.”

## Instructions for the agent

1. Check the checkout, local instructions and Git status. Look for Git, Bash, Python 3.10+ and uv. Preserve existing work and leave notes and keys alone.
2. Start with the three built-in skills and on-demand skillsets. Read [saved selections](skills/skills.json). Suggest [optional packs](skills/README.md#packs) only for individual skills the user wants installed. If preferences are unclear, use the saved choices. Offer `--brief` only if the user wants the entire [rules file](AGENTS.md) across Codex projects.
3. Run `./setup.sh --dry-run` with the chosen flags. Report downloads, link conflicts, memory location and rule changes. The MCP also downloads locked Python dependencies on first use. Respect offline requests. Never switch an active checkout silently.
4. Apply the reviewed settings with `--yes` in place of `--dry-run` once authorized. Keep the clone in place. Run `uv sync --locked` to prepare the MCP environment.
5. Follow the [project connection instructions](mcps/README.md#wizzhq) for this checkout. Preserve unrelated servers and stop on a conflicting WIZZHQ entry. Leave external integrations, GitHub sync and publishing alone.
6. Verify the installed links and the server separately. Use `skillset_list` if the new tools are available, otherwise report that a fresh chat is needed. Never create real memories as a smoke test. Give the repeat command printed by setup.
