[WIZZHQ](../README.md) / MCP servers

# MCP servers

## WIZZHQ

Register one **stdio** server named `wizzhq` in the target T3 Code project. Use the absolute path printed by setup as the command, with no arguments. The host needs `uv` on its PATH. The executable resolves its own checkout regardless of the agent's working directory.

```json
{
  "name": "wizzhq",
  "server": {
    "command": "/absolute/path/to/WIZZHQ/wizzhq",
    "args": [],
    "enabled": true
  }
}
```

In T3 Code, have the agent check both environment and project servers. Reuse a matching entry or add the project entry with the MCP server tool. Each connected project has access to the same notes in this checkout. Remove the entry to disconnect it.

| MCP tool | Use |
| --- | --- |
| `skillset_list` | Get descriptions and names without loading skill bodies. |
| `skillset_load` | Read a named bundle. The agent tracks the choice per chat. |
| `memory_search` | Find a phrase or filename, up to 12 excerpts. |
| `memory_read` | Read a relative path and its current revision. |
| `memory_save` | Create a new project or miscellaneous note. |
| `memory_update` | Replace a note with the complete text and revision from a read. |
| `memory_delete` | Delete a project or miscellaneous note with its current revision. |

Use lowercase slugs under `projects/` or `misc/` and a `.md` suffix. Notes are limited to 64 KiB each. If a revision is stale, read again and merge. The server also offers a `skillset` prompt for clients with MCP prompt support.

## External servers

 [mcps.json](mcps.json) contains 11 optional configurations for T3 Code. All start disabled. Cloning the repo or editing the catalog leaves your running agents unchanged.

## Choose a server

The links open each provider's setup instructions.

| Server | Use it for | Setup |
| --- | --- | --- |
| [Context7](https://github.com/upstash/context7) | Look up library APIs and examples | Supply `CONTEXT7_API_KEY` in the environment running T3 Code. |
| [GitHub](https://github.com/github/github-mcp-server) | Inspect issues, pull requests and code | Check for an existing GitHub connection first. Use OAuth or a scoped token. |
| [Playwright](https://github.com/microsoft/playwright-mcp) | Test a browser workflow | Local. The example uses an isolated browser profile. |
| [Chrome DevTools](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Diagnose slow pages and network errors | Local. Requires Chrome. Usage statistics are disabled. |
| [Exa](https://docs.exa.ai/reference/exa-mcp) | Search the web for sources | Connect your Exa account when prompted. |
| [Firecrawl](https://docs.firecrawl.dev/mcp-server) | Extract structured content from websites | Use the hosted OAuth endpoint. |
| [Supabase](https://supabase.com/docs/guides/getting-started/mcp) | Inspect a development database | Replace `YOUR_PROJECT_REF` locally. Keep read-only mode enabled. |
| [Figma](https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/) | Read design context from a Figma link | Sign in with an account that can view the design. |
| [shadcn](https://ui.shadcn.com/docs/mcp) | Find UI components in registries | Local. Run in the target project for project-specific registries. |
| [Cloudflare](https://developers.cloudflare.com/agents/model-context-protocol/mcp-servers-for-cloudflare/) | Inspect Cloudflare resources | Limit access to the account and permissions you need. |
| [Sentry](https://docs.sentry.io/product/sentry-mcp/) | Investigate reported errors | Sign in and select the relevant organization and project. |

## Connect one project

Open the target project in T3 Code. Give the agent access to this checkout or paste one catalog entry. For example, send this request in chat.

> Read the Playwright entry in WIZZHQ's mcps/mcps.json. Check for an existing server first. Add it to this project only using T3 Code's MCP server tool. Enable it, keep the listed arguments, and leave other servers alone.

Each entry pairs a server name with a `server` object. The `docs` field is for reference. Use the name and server settings for the selected entry only. Set `enabled` to `true` on the live configuration. You can keep the shared file unchanged.

- **Local servers** run code through `npx` on the agent machine. Use Node.js 22.12+ on the 22.x line or Node.js 24 with npm. Review the package and arguments first. The first launch may download dependencies.
- **Hosted servers** receive requests over HTTPS. Complete the provider's sign-in flow if prompted. Keep credentials in the host's secret storage or environment. Never paste tokens into chat or commit them to your fork.

## Check the connection

Start a fresh chat in the same project. Ask the agent to use the selected server explicitly and report which tool ran.

> Use Playwright MCP to open https://example.com, report its page title, then close the tab.

Expect **Example Domain**. A missing tool means the connection still needs checking. Verify project scope, sign-in, and local prerequisites before adding another copy.

To undo the example, ask T3 Code to remove only the project-level Playwright server you added. Leave any shared server intact.
