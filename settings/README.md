[WIZZHQ](../README.md) / Settings

# Settings

Run commands from your WIZZHQ checkout. `./scripts/settings.sh` shows the built-in skills, saved selections, available packs, Codex rule link and memory configuration. It makes no network requests. V2 reads local notes from `.wizzhq/memory/`. Use `$skillset list` to check the MCP connection.

## Choose skills

```bash
./scripts/settings.sh --enable design-ui test-and-fix
./scripts/settings.sh --disable design-ui
./scripts/update.sh --dry-run
./scripts/update.sh
```

The first two commands save choices in [skills.json](../skills/skills.json). This example leaves only `test-and-fix` enabled from the pair. Update applies your saved choices. For groups, [setup with a pack](../skills/README.md#packs) selects and links skills in one step.

Commit and push the catalog to share selections across devices. [Refresh your fork](../scripts/README.md#refresh-your-setup) on the other device.

## Short replies

Edit [AGENTS.md](../AGENTS.md) to customize the rules. Within this checkout, [Codex](https://developers.openai.com/codex/guides/agents-md/) reads that file. [Claude Code](https://code.claude.com/docs/en/memory) and [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) use the adjacent import files.

To apply the same instructions to Codex across projects on this machine, run the following.

```bash
./scripts/settings.sh --rules on --dry-run
./scripts/settings.sh --rules on
```

This links the file into `$CODEX_HOME/AGENTS.md` or `~/.codex/AGENTS.md`. Review changes from your fork before updating. A linked file changes with the checkout. Existing files are preserved. If one already exists, merge the preferences you want manually. Project instructions and overrides can take precedence.

Run `./scripts/settings.sh --rules off` to remove only this checkout’s link. Open a fresh chat after changing instructions.

## One project only

For another project, copy [AGENTS.md](../AGENTS.md), [CLAUDE.md](../CLAUDE.md) and [GEMINI.md](../GEMINI.md) together. Merge existing instructions instead of overwriting them. Copies stay independent of future updates.

## What stays on each device

Local notes, Git credentials, skill links, global rule links and [MCP connections](../mcps/README.md) stay local. Connect each device separately.
