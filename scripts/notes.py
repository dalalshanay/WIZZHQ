"""Shared layout for WIZZHQ Markdown notes."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MEMORY = ROOT / "memory"
USER_TEMPLATE = (ROOT / "memory.example/user.md").read_text(encoding="utf-8")
FOLDERS = ("projects", "misc")


def check_layout():
    if MEMORY.is_symlink() or any((MEMORY / folder).is_symlink() for folder in FOLDERS):
        raise ValueError("Memory directories must not be symlinks.")
    subprocess.run(["git", "check-ignore", "-q", "memory/user.md"], cwd=ROOT, check=True)
    if subprocess.check_output(["git", "ls-files", "--", "memory"], cwd=ROOT):
        raise ValueError("The settings repository must not track memory files.")
    if (ROOT / ".wizzhq/memory.json").exists() and (
        not (MEMORY / "user.md").is_file()
        or any(not (MEMORY / folder).is_dir() for folder in FOLDERS)
    ):
        raise ValueError("Memory layout missing. Restore the folder or reconnect from a fresh clone.")
    user = MEMORY / "user.md"
    if user.is_symlink() or (user.exists() and not user.is_file()):
        raise ValueError("Expected a regular memory/user.md file.")


def initialize():
    check_layout()
    for folder in FOLDERS:
        (MEMORY / folder).mkdir(parents=True, exist_ok=True)
    user = MEMORY / "user.md"
    if not user.exists():
        with user.open("x", encoding="utf-8") as f:
            f.write(USER_TEMPLATE)
