"""Manage local WIZZHQ memory and Codex skill links for this checkout."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from local_memory import MEMORY, initialize
from notes import ROOT

CACHE = ROOT / ".wizzhq"
LINKS = Path.home() / ".agents/skills"
BUILTINS = {name: ROOT / "skills" / name for name in ("remember", "skillset", "swarm")}
CATALOG = ROOT / "skills/skills.json"
RULES = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "AGENTS.md"


def git(folder, *args):
    return subprocess.check_output(["git", "-C", str(folder), *args], text=True).strip()


def selection(catalog, packs):
    result = BUILTINS.copy()
    requested = {name for pack in packs for name in catalog["packs"][pack]}

    def select(skill, target):
        name = skill["name"]
        if name in requested:
            skill["enabled"] = True
        if skill["enabled"] is not True:
            return
        if not re.fullmatch("[a-z0-9-]+", name) or name in result:
            raise ValueError(f"Invalid or duplicate skill: {name}")
        result[name] = target

    for skill in catalog.get("local", []):
        select(skill, ROOT / "skills" / skill["name"])
    for source in catalog["sources"]:
        repo, ref = source["source"], source["ref"]
        if not (re.fullmatch(r"[\w-]+/[\w.-]+", repo) and re.fullmatch("[0-9a-f]{40}", ref)):
            raise ValueError(f"Invalid GitHub source or pin: {repo} {ref}")
        for skill in source["skills"]:
            path = skill["path"]
            if not re.fullmatch(r"skills/[\w/-]+", path):
                raise ValueError(f"Invalid skill path: {path}")
            select(skill, CACHE / repo / ref / path)
    missing = requested.difference(result)
    if missing:
        raise ValueError(f"Unknown skills in pack: {', '.join(sorted(missing))}")
    return result


def prepare(target):
    if target.parent == ROOT / "skills":
        entry = target / "SKILL.md"
        if target.resolve() != target or not entry.is_file() or entry.is_symlink():
            raise ValueError(f"Check the local skill folder: {target}")
        return
    owner, repo, ref = target.relative_to(CACHE).parts[:3]
    checkout = CACHE / owner / repo / ref
    if not checkout.exists():
        checkout.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=checkout.parent) as tmp:
            git(tmp, "init", "-q")
            git(tmp, "fetch", "--depth=1", f"https://github.com/{owner}/{repo}.git", ref)
            git(tmp, "checkout", "-q", "--detach", ref)
            Path(tmp).rename(checkout)
    if (git(checkout, "rev-parse", "HEAD") != ref or target.resolve() != target
            or not (target / "SKILL.md").is_file() or (target / "SKILL.md").is_symlink()):
        raise ValueError(f"Check the pinned skill folder: {target}")


def managed(link):
    if not link.is_symlink():
        return False
    target = Path(os.readlink(link))
    if target == ROOT / "skills" / link.name:
        return True
    return CACHE in target.parents and ".." not in target.parts and bool(
        re.fullmatch(r"[\w-]+/[\w.-]+/[0-9a-f]{40}/skills/[\w/-]+", str(target.relative_to(CACHE)))
    )


def rule_linked():
    return RULES.is_symlink() and Path(os.readlink(RULES)) == ROOT / "AGENTS.md"


def change_rules(enable, dry_run):
    if enable and os.path.lexists(RULES) and not rule_linked():
        raise ValueError(f"Existing rules preserved: {RULES}. Merge your preferences manually.")
    if enable == rule_linked():
        return
    print("Link" if enable else "Unlink", RULES)
    if not dry_run:
        if enable:
            RULES.parent.mkdir(parents=True, exist_ok=True)
            RULES.symlink_to(ROOT / "AGENTS.md")
        else:
            RULES.unlink()


def settings(catalog, args):
    skills = list(catalog.get("local", []))
    for source in catalog["sources"]:
        skills.extend(source["skills"])
    if args.rules:
        if args.enable or args.disable:
            raise ValueError("Change rules separately from skills.")
        change_rules(args.rules == "on", args.dry_run)
        return
    if not args.enable and not args.disable:
        print("Built in:", ", ".join(BUILTINS))
        for flag in (True, False):
            names = [s["name"] for s in skills if s["enabled"] is flag]
            print("Enabled:" if flag else "Disabled:", ", ".join(names) or "none")
        print("Packs:", ", ".join(catalog.get("packs", {})) or "none")
        print("Codex rules:", "linked" if rule_linked() else "not linked")
        print("Memory: local only", MEMORY)
        return
    if set(args.enable) & set(args.disable):
        raise ValueError("Choose one setting per skill.")
    unknown = set(args.enable + args.disable) - {s["name"] for s in skills}
    if unknown:
        raise ValueError("Unknown optional skills: " + ", ".join(sorted(unknown)))
    for skill in skills:
        if skill["name"] in args.enable + args.disable:
            skill["enabled"] = skill["name"] in args.enable
    save_catalog(catalog, args.dry_run)
    if not args.dry_run:
        print("Apply selections with ./scripts/update.sh")


def save_catalog(catalog, dry_run):
    contents = json.dumps(catalog, indent=2) + "\n"
    if contents == CATALOG.read_text():
        print("Skill settings unchanged.")
        return
    if dry_run:
        print("Would update", CATALOG)
        return
    with tempfile.NamedTemporaryFile(mode="w", dir=CATALOG.parent, delete=False) as tmp:
        tmp.write(contents)
    os.chmod(tmp.name, CATALOG.stat().st_mode & 0o777)
    os.replace(tmp.name, CATALOG)
    print("Saved skill selections in skills/skills.json.")


def check_links(desired):
    for name in desired:
        link = LINKS / name
        if os.path.lexists(link) and not managed(link):
            if link.is_symlink():
                raise ValueError(f"Keeping {name} linked to {link.readlink()}. "
                                 "Use the existing checkout or unlink it there before switching.")
            raise ValueError(f"Existing skill preserved: {link}. Resolve the conflict before retrying.")


def apply(action, desired, catalog, packs, dry_run, log=print):
    check_links(desired)
    if desired:
        log("Check or create local memory:", MEMORY, flush=True)
        if not dry_run:
            initialize()
            if (ROOT / "MEMORY.md").is_file():
                log("Legacy MEMORY.md stays unchanged.")
            for target in desired.values():
                prepare(target)
            LINKS.mkdir(parents=True, exist_ok=True)
    if action != "setup" and LINKS.is_dir():
        for link in LINKS.iterdir():
            if link.name not in desired and managed(link):
                log("Unlink", link)
                if not dry_run:
                    link.unlink()
    for name, target in desired.items():
        link = LINKS / name
        if link.is_symlink() and os.readlink(link) == str(target):
            log("Keep", link)
            continue
        log("Link", link, "to", target)
        if not dry_run:
            if managed(link):
                link.unlink()
            link.symlink_to(target, target_is_directory=True)
    if action == "uninstall":
        change_rules(False, dry_run)
    if packs:
        log("Enable packs in skills/skills.json:", ", ".join(packs))
        save_catalog(catalog, dry_run)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["setup", "update", "uninstall", "settings"])
    parser.add_argument("--pack", action="append", default=[], help="Enable a pack and save its flags (setup only, repeatable)")
    parser.add_argument("--dry-run", action="store_true", help="Preview link changes without writing or fetching")
    parser.add_argument("--enable", nargs="+", default=[], metavar="SKILL")
    parser.add_argument("--disable", nargs="+", default=[], metavar="SKILL")
    parser.add_argument("--rules", choices=["on", "off"], help="Link WIZZHQ rules for Codex across projects")
    args = parser.parse_args()
    if args.action != "settings" and (args.rules or args.enable or args.disable):
        parser.error("Use scripts/settings.sh to change preferences")
    if args.pack and args.action != "setup":
        parser.error("--pack is only available during setup")
    catalog = None
    desired = {}
    if args.action != "uninstall":
        catalog = json.loads(CATALOG.read_text())
        if args.action == "settings":
            settings(catalog, args)
            return
        for pack in args.pack:
            if pack not in catalog.get("packs", {}):
                parser.error(f"Unknown pack: {pack}. Choose from {', '.join(catalog.get('packs', {}))}")
        desired = selection(catalog, args.pack)
    apply(args.action, desired, catalog, args.pack, args.dry_run)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"WIZZHQ: {error}")
