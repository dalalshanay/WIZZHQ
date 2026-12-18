"""On-demand, read-only skill bundles. The caller owns conversation state."""
import json
import re

from notes import ROOT

SETS = ROOT / "skillsets"
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")


def catalog():
    result = {}
    for path in sorted(SETS.glob("*.json")):
        if path.resolve() != path or not SLUG.fullmatch(path.stem):
            raise ValueError("Invalid skillset manifest path.")
        spec = json.loads(path.read_text(encoding="utf-8"))
        names = spec.get("skills")
        if (not isinstance(spec.get("description"), str) or not isinstance(names, list)
                or not 5 <= len(names) <= 7
                or not all(isinstance(name, str) and SLUG.fullmatch(name) for name in names)
                or len(names) != len(set(names))):
            raise ValueError(f"Expected a description and 5-7 distinct skills in {path.name}.")
        result[path.stem] = {"description": spec["description"], "skills": names}
    return result


def skillset_list() -> dict:
    """List available skillsets and member names. In auto mode choose the best fit for the user's task."""
    return catalog()


def skillset_load(name: str) -> dict:
    """Return one skillset's local instructions. Prefer explicit selection. Apply only relevant steps in this chat."""
    choices = catalog()
    if name not in choices:
        raise ValueError("Choose a skillset from " + ", ".join(choices))
    instructions = {}
    for skill in choices[name]["skills"]:
        path = ROOT / "skills" / skill / "SKILL.md"
        if path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError(f"Missing or linked skill: {skill}")
        instructions[skill] = path.read_text(encoding="utf-8")
    return {"name": name, "instructions": instructions}
