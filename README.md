<p align="center">
  <img src="assets/icon.svg" width="72" height="72" alt="">
</p>

<h1 align="center">WIZZHQ v2</h1>

<p align="center">
  A forkable setup for <a href="https://t3.codes">T3 Code</a> agents.<br>
  Local Markdown memory and on-demand skillsets through one MCP server.
</p>

<p align="center">
  <a href="#quick-start"><strong>Quick start</strong></a> ·
  <a href="#local-memory">Memory</a> ·
  <a href="#skillsets">Skillsets</a> ·
  <a href="skills/README.md">Skills</a> ·
  <a href="mcps/README.md">MCP servers</a> ·
  <a href="settings/README.md">Agent settings</a>
</p>

## Quick start

Use Linux, macOS or WSL with Git, Bash, Python 3.10+ and [uv](https://docs.astral.sh/uv/). This preview lives on the **v2** branch. For your own settings, fork with all branches and substitute your fork's URL.

```bash
git clone --branch v2 https://github.com/dalalshanay/WIZZHQ.git
cd WIZZHQ
./setup.sh
```

Press Enter to keep saved selections. The MCP already includes all three skillsets. Add optional skills only if you want them available individually. Setup previews changes, preserves unrelated links and prints a command to repeat your choices.

**Connect the server in T3 Code.** Open the clone and send this request.

> Add this checkout's wizzhq executable as a project-only stdio MCP server named wizzhq. Use its absolute path. Keep other servers unchanged.

The first launch installs locked dependencies into the checkout's virtual environment. Start a fresh chat and try `$skillset list`. [Connection details](mcps/README.md#wizzhq) · [Chat-guided installation](INSTALL.md) · [Settings](settings/README.md)

## Skillsets

| In chat | What happens |
| --- | --- |
| `$skillset coding Fix the failing checkout test` | Trace the failure, test a fix and review the change. |
| `$skillset frontend Review the sign-up page` | Check layout, interaction states and keyboard access. |
| `$skillset research Compare two storage options` | Find sources, check claims and explain trade-offs. |
| `$skillset auto` | Let the agent pick one relevant set as tasks change. This is the default. |
| `$skillset off` | Stop using bundles in this chat. |
| `$swarm Review my patch` | Ask which agents to use before delegating. Requires host support. |

Each [skillset](skillsets/) contains five reusable skills. An explicit selection stays in that conversation until changed. The agent manages selection using [working rules](AGENTS.md) and the [skillset skill](skills/skillset/SKILL.md). The server supplies instructions on demand without switching settings for other chats.

## Local memory

Ask `$remember Orbit is my offline browser for developers.` Later ask “What is Orbit for?” The agent can search local notes and read only relevant matches.

```text
.wizzhq/memory/
├── user.md              Preferences and goals
├── projects/orbit.md    One file per project
└── misc/desk.md         Other topics
```

Notes are plaintext, ignored by Git and local to the checkout running the MCP. Any agent connected to that server can request notes. Retrieved snippets enter the agent's context. Keep credentials out. Back up notes privately before removing the clone.

**Upgrading from v1?** The server leaves the old `memory/` folder, sync configuration and keys alone. It never pushes notes. Copy only facts you want into v2. A previously enabled watcher can still sync the old folder independently.

## Customize

- [Core preferences](AGENTS.md) keep replies concise and changes focused. Use `./setup.sh --pack core --brief` for the optional Caveman, Ponytail and Karpathy skills plus shared Codex rules.
- [Edit skillsets](skills/README.md) without globally installing every skill.
- [Connect GitHub, Firecrawl and other MCPs](mcps/README.md) separately.
- [Update, test or uninstall](scripts/README.md) while preserving your notes.
