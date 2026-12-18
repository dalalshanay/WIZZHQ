[WIZZHQ](../README.md) / Skills

# Skills

## Built in

Setup links [remember](remember/SKILL.md) for requested saves, [skillset](skillset/SKILL.md) for on-demand instructions and [swarm](swarm/SKILL.md) for choosing agents. The first two require the [local MCP](../mcps/README.md#wizzhq). GitHub sync skills remain available as legacy files only.

## On-demand skillsets

- [Coding](../skillsets/coding.json) covers scope, code tracing, testing, refactoring and diff review.
- [Frontend](../skillsets/frontend.json) covers interface design, states, keyboard access, responsive layouts and testing.
- [Research](../skillsets/research.json) covers scope, source discovery, evidence, comparisons and briefs.

Create a JSON file in [skillsets/](../skillsets/) with a short `description` and a `skills` list of five to seven distinct names. Each name must match a real `skills/<name>/SKILL.md` in this checkout. Use lowercase letters, digits and hyphens. Reuse skills across sets. The server reads manifests on each call and returns bodies only for the requested set.

These skills stay in the repository. The optional install packs below create persistent links for direct invocation. Review community sources before enabling them.

## Local workflows

These WIZZHQ skills work without downloading other skills.

| Skill | When to use it |
| --- | --- |
| [design-ui](design-ui/SKILL.md) | Design or review a screen, refine its layout and check responsiveness and accessibility. |
| [test-and-fix](test-and-fix/SKILL.md) | Reproduce a bug or specify new behavior, test the change and verify the result. |

## Community skills

| Skill | When to use it |
| --- | --- |
| [ponytail](https://github.com/DietrichGebert/ponytail/blob/c01848810e995f356b91dfcf5d1d24fa8c5dda67/skills/ponytail/SKILL.md) | Favor simple solutions and reuse. |
| [caveman](https://github.com/JuliusBrussee/caveman/blob/c5fea1e0b4f1a619f1c92f0ca5faa78d746bff97/skills/caveman/SKILL.md) | Keep agent responses brief. |
| [karpathy-guidelines](https://github.com/multica-ai/andrej-karpathy-skills/blob/2c606141936f1eeef17fa3043a72095b4765b9c2/skills/karpathy-guidelines/SKILL.md) | State assumptions, make focused edits and define how to verify the result. |
| [grill-me](https://github.com/mattpocock/skills/blob/61703f8f71d668e40369940cc95e0d758d02e67b/skills/productivity/grill-me/SKILL.md) | Pressure-test a proposal through focused questions. |
| [research](https://github.com/mattpocock/skills/blob/61703f8f71d668e40369940cc95e0d758d02e67b/skills/engineering/research/SKILL.md) | Collect primary sources and write up findings. Assumes a host with background agents. |
| [codebase-design](https://github.com/mattpocock/skills/blob/61703f8f71d668e40369940cc95e0d758d02e67b/skills/engineering/codebase-design/SKILL.md) | Decide where module boundaries belong. |
| [deslop](https://github.com/ADWilkinson/astack/blob/98c2f788e617a4f47cc6fc80e825e8f9938ed598/skills/deslop/SKILL.md) | Tighten generic copy, interface text and code. |
| [find-skills](https://github.com/vercel-labs/skills/blob/97dc068369c333513f644050f39315cb745d73d4/skills/find-skills/SKILL.md) | Search beyond this collection. |
| [skill-creator](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/skill-creator/SKILL.md) | Write and evaluate a reusable skill. |

Multica's Karpathy guidelines adapt Andrej Karpathy’s observations on coding agents. Andrew Wilkinson's `deslop` scripts need Node.js 20+. Check whether your host already provides `skill-creator` before enabling another copy.

## Packs

| Pack | Includes |
| --- | --- |
| `core` | `caveman`, `ponytail` and `karpathy-guidelines` |
| `coding` | `test-and-fix` and `karpathy-guidelines` |
| `design` | `design-ui` |
| `research` | `research` and `grill-me` |
| `workflows` | `design-ui` and `test-and-fix` |
| `essentials` | Both workflows plus `karpathy-guidelines`, `grill-me`, `research` and `deslop` |

Preview a pack from the WIZZHQ root. Run setup to save its selections in [skills.json](skills.json).

```bash
./scripts/setup.sh --pack workflows --dry-run
./scripts/setup.sh --pack workflows
```

## Setup

Use [settings](../settings/README.md) to change individual skills. Preview the update before applying it. Update removes links managed by this checkout for disabled or retired skills. Independently installed skills stay in place.

```bash
./scripts/settings.sh --enable test-and-fix
./scripts/update.sh --dry-run
./scripts/update.sh
```

Start a fresh chat to use the selected skills. For example, try `$test-and-fix Reproduce the empty search bug and add a regression test.`

### Maintain your fork

The `local` list maps each name to a folder in this checkout. Community entries use a GitHub repository, pinned commit (`ref`) and skill folder (`path`). Review changes before updating a pin. Update the links here and run the update script to apply it.
