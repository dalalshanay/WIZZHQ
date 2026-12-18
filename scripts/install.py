"""Guide a WIZZHQ install or preview a repeatable setup command."""
import argparse
import json
import os
import shlex
import subprocess
import sys

import manage
from local_memory import MEMORY, check_layout
from notes import ROOT

TITLES = {
    "core": "Short replies and focused code changes",
    "coding": "Write and debug code",
    "design": "Design interfaces",
    "research": "Research and plan",
    "workflows": "Design and debug with bundled skills",
    "essentials": "Code, design, research and cleanup",
}


def heading(title):
    color = sys.stdout.isatty() and "NO_COLOR" not in os.environ and os.getenv("TERM") != "dumb"
    print(f"\n\033[1;38;5;205m  {title}\033[0m" if color else f"\n  {title}")


def ask(prompt):
    try:
        return input("  " + prompt + "  ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        sys.exit("\n  Cancelled. Nothing changed.")


def confirm(prompt):
    while True:
        answer = ask(prompt + " [y/N]")
        if answer in ("y", "yes", "n", "no", ""):
            return answer in ("y", "yes")
        print("  Enter y or n.")


def choose(packs):
    heading("01   Extra installed skills")
    for number, (name, skills) in enumerate(packs.items(), 1):
        print(f"  {number}    {TITLES.get(name, name)}")
        print("       " + ", ".join(skills))
    print("\n  The MCP already offers coding, frontend and research on demand.")
    print("  Pick optional extras by number, or press Enter for saved settings.")
    options = {str(i): name for i, name in enumerate(packs, 1)}
    while True:
        keys = ask("Packs >").replace(",", " ").split()
        if all(key in options for key in keys):
            return list(dict.fromkeys(options[key] for key in keys))
        print("  Choose numbers from the list above.")


def preview(desired, packs, brief):
    heading("Your setup")
    print("  Built in    " + ", ".join(manage.BUILTINS))
    extras = [name for name in desired if name not in manage.BUILTINS]
    print("  Extra       " + (", ".join(extras) or "none"))
    print(f"  Skills      {manage.LINKS}")
    if packs:
        print("  Settings    Save pack selections in skills/skills.json")
    print(f"  Memory      Local only  ·  {MEMORY}")
    print(f"  MCP         Register this command in T3 Code  ·  {ROOT / 'wizzhq'}")
    if manage.rule_linked():
        print("  Codex       WIZZHQ rules already linked")
    elif brief:
        print(f"  Codex       Link AGENTS.md across projects at {manage.RULES}")
    else:
        print("  Codex       Keep current rules")
    downloads = set()
    for target in desired.values():
        if target.parent == ROOT / "skills":
            manage.prepare(target)  # Local check only.
        else:
            owner, repo, ref = target.relative_to(manage.CACHE).parts[:3]
            if not (manage.CACHE / owner / repo / ref).exists():
                downloads.add(f"{owner}/{repo}@{ref[:10]}")
    print("  Downloads   " + ("\n              ".join(sorted(downloads)) or "none"))
    print(flush=True)
    check_layout()
    manage.check_links(desired)
    if brief:
        if os.path.lexists(manage.RULES) and not manage.rule_linked():
            raise ValueError(f"Existing rules preserved at {manage.RULES}. Retry without --brief.")
        if not (ROOT / "AGENTS.md").is_file():
            raise ValueError("Missing AGENTS.md in this checkout.")
    command = ["./setup.sh"]
    for pack in packs:
        command.extend(["--pack", pack])
    if brief or manage.rule_linked():
        command.append("--brief")
    print("  Repeat from the same fork")
    print("  " + shlex.join(command + ["--yes"]))


def main():
    original = manage.CATALOG.read_text()
    catalog = json.loads(original)
    packs = catalog.get("packs", {})
    parser = argparse.ArgumentParser(prog="./setup.sh", description=__doc__)
    parser.add_argument("--pack", action="append", choices=packs, default=[], help="Add a pack (repeatable)")
    parser.add_argument("--brief", action="store_true", help="Link WIZZHQ's global Codex rules")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Preview without writes or downloads")
    mode.add_argument("--yes", action="store_true", help="Apply these choices without prompting")
    args = parser.parse_args()

    heading("W I Z Z H Q    /    Setup")
    if len(sys.argv) == 1:
        if not sys.stdin.isatty():
            parser.error("Use --dry-run for a preview or --yes to apply saved selections.")
        args.pack = choose(packs)
        heading("02   How should Codex respond?")
        if os.path.lexists(manage.RULES):
            print("  Keeping existing rules at", manage.RULES)
        else:
            print("  WIZZHQ asks for short replies, focused edits and verification.")
            args.brief = confirm("Use these rules across Codex projects?")
    desired = manage.selection(catalog, args.pack)
    preview(desired, args.pack, args.brief)
    if args.dry_run:
        print("\n  Preview only. Nothing changed.")
        return
    if not args.yes and not confirm("Apply this setup?"):
        print("  Cancelled. Nothing changed.")
        return

    heading("Installing")
    if original != manage.CATALOG.read_text():
        raise ValueError("Skill selections changed during setup. Run setup again.")
    manage.apply("setup", desired, catalog, args.pack, False, log=lambda *a, **kw: None)
    if args.brief:
        manage.change_rules(True, False)
    for name, target in desired.items():
        link = manage.LINKS / name
        if not link.samefile(target) or not (link / "SKILL.md").is_file():
            raise ValueError(f"Check the skill link at {link}.")
    heading(f"Ready   /   {len(desired)} skills verified")
    print(f"  Connect WIZZHQ in T3 Code as a stdio server using {ROOT / 'wizzhq'}")
    print("  Requires uv. Then try $skillset list in a fresh chat.")
    print("\n  Optional MCP connections   mcps/README.md")
    print("  Undo this checkout's links   ./scripts/uninstall.sh\n")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"\n  WIZZHQ: {error}")
