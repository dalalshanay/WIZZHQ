[WIZZHQ](../README.md) / Setup

# Manage your setup

Run these commands from the WIZZHQ root. Each setup command below accepts `--dry-run` to preview link changes without writing files or fetching skills.

## Guided setup

Run `./setup.sh` in a terminal or use [setup in chat](../INSTALL.md). Press Enter at the pack prompt to keep saved choices. Choose multiple numbers to combine packs. Global Codex rules are optional on each device.

For a repeatable setup, use the command printed in the preview. For example, on a fresh fork the following adds both local workflows and short replies across Codex projects.

```bash
./setup.sh --pack workflows --brief --dry-run
./setup.sh --pack workflows --brief --yes
```

`--dry-run` checks for conflicts without fetching or writing. `--yes` applies the specified options without prompts. Both skip the menu. Each `--pack` adds to existing selections. Save changes to `skills/skills.json` in your fork if you want them on your next device. Run `./setup.sh --yes` there to apply saved skills. The optional `--brief` flag links the entire [AGENTS.md](../AGENTS.md), including work and memory rules.

## Commands

| Command | What changes |
| --- | --- |
| `./scripts/setup.sh` | Create missing memory, link the three built-in skills, and add or refresh selected skills. |
| `./scripts/setup.sh --pack essentials` | Add six skills and save their flags in [skills.json](../skills/skills.json). See [available packs](../skills/README.md#packs). |
| `./scripts/update.sh` | Run the same setup and remove this checkout's links for skills you disabled. |
| `./scripts/uninstall.sh` | Remove this checkout’s skill links and optional Codex rule link. Keep notes, downloads and selections. |

Setup and update read [skills.json](../skills/skills.json). They link local skills directly. For community skills they fetch the pinned Git revisions into `.wizzhq/` and link the selected folders into `~/.agents/skills/`. Update uses the pins in your local checkout. To change versions, [review the source and edit the pin](../skills/README.md#maintain-your-fork).

**Moving your clone?** Run uninstall before moving it, then run setup from the new location. Keep the ignored `.wizzhq/` folder with the clone. Recreate the virtual environment at its new path and update the MCP command.

See [settings](../settings/README.md) to inspect or change skills and agent rules.

## Run the MCP

Install [uv](https://docs.astral.sh/uv/), run `uv sync --locked` and [register the launcher](../mcps/README.md#wizzhq). Setup links skills. Server registration is separate. The launcher runs over stdin and stdout, so launching it alone waits for a client.

V2 notes live under `.wizzhq/memory/`. They are plain Markdown. Never commit the cache or keys. Legacy `scripts/memory.py` manages a separate v1 store and is unnecessary for v2.

## Verify

```bash
./scripts/test.sh
uv run --locked python scripts/test-mcp.py
```

The first command tests the installer in a disposable home. The second uses the MCP SDK to start the actual launcher in a temporary clone, call tools and check persistence across restarts. The separate legacy sync tests use `./scripts/test-memory.sh` with Python's cryptography package.

## Update and remove

After reviewing upstream changes, update a clean checkout with `git pull --ff-only`, then `uv sync --locked`. Preview link changes with `./scripts/update.sh --dry-run` before `./scripts/update.sh`. Restart the server and open a fresh chat.

To remove the setup, disconnect the project MCP entry. Run `./scripts/uninstall.sh --dry-run` and then `./scripts/uninstall.sh`. Notes, selections and downloads remain on disk. Back up private notes before deleting the checkout.

## Troubleshooting

- **Existing skill preserved** — Check which checkout owns the active link. Leave it in place if you still use it. The MCP also works without global links through its tools and prompt.
- **Missing tools** — Check the launcher's absolute path and the host's access to uv. Run the MCP test above.
- **Missing notes** — Verify which checkout runs the MCP. Each checkout has a separate local store.
