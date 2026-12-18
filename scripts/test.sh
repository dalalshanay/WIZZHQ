#!/usr/bin/env bash
# Exercise setup and management commands against a disposable home and local Git fixture.
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
export GIT_CONFIG_GLOBAL="$tmp/gitconfig"
export HOME="$tmp/test home" GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file
export CODEX_HOME="$HOME/.codex"
mkdir -p "$HOME" "$tmp/fork"
cp -R setup.sh AGENTS.md .gitignore memory.example skills scripts "$tmp/fork/"
cd "$tmp/fork"
git init -q
links="$HOME/.agents/skills"
# Preview, cancellation and conflicts leave the fork and home unchanged.
cp skills/skills.json "$tmp/original.json"
./setup.sh --pack coding --pack research --brief --dry-run > "$tmp/preview"
grep -q 'mattpocock/skills@' "$tmp/preview"
grep -q 'multica-ai/andrej-karpathy-skills@' "$tmp/preview"
grep -q './setup.sh --pack coding --pack research --brief --yes' "$tmp/preview"
printf 'n\n' | ./setup.sh --pack design
if ./setup.sh --yes --dry-run 2>/dev/null; then exit 1; fi
if ./setup.sh --pack unknown --yes 2>/dev/null; then exit 1; fi
test ! -e "$CODEX_HOME"
mkdir -p "$CODEX_HOME"
echo existing > "$CODEX_HOME/AGENTS.md"
if ./setup.sh --brief --yes 2>/dev/null; then exit 1; fi
grep -qx existing "$CODEX_HOME/AGENTS.md"
rm "$CODEX_HOME/AGENTS.md"
test ! -e .wizzhq/memory && test ! -e "$links" && test ! -e .wizzhq || exit 1
cmp "$tmp/original.json" skills/skills.json

# Exercise the real terminal prompts, including correction and overlap.
python3 - <<'PYTEST'
import os
import pty
import subprocess

master, slave = pty.openpty()
try:
    os.write(master, b"7\n2,4\ny\ny\n")
    result = subprocess.run(["./setup.sh"], stdin=slave, stdout=subprocess.PIPE,
                            check=True, timeout=15, text=True)
    assert "5 skills verified" in result.stdout, result.stdout
    assert "--pack design --pack workflows --brief --yes" in result.stdout
finally:
    os.close(master)
    os.close(slave)
PYTEST
test "$CODEX_HOME/AGENTS.md" -ef AGENTS.md
test "$links/test-and-fix" -ef skills/test-and-fix
test "$links/design-ui" -ef skills/design-ui
echo personal >> .wizzhq/memory/user.md
./setup.sh --yes
grep -qx personal .wizzhq/memory/user.md
scripts/uninstall.sh
cp "$tmp/original.json" skills/skills.json
mv .wizzhq/memory "$tmp/kept-memory"
mv "$links" "$tmp/old-links"
mkdir -p "$links"
ln -s "$tmp/personal/skills/remember" "$links/remember"
if ./setup.sh --pack design --dry-run >"$tmp/preview" 2>"$tmp/error"; then exit 1; fi
grep -q 'Extra .*design-ui' "$tmp/preview"
grep -q 'personal/skills/remember' "$tmp/error"
if ./setup.sh --yes 2>"$tmp/error"; then exit 1; fi
grep -q 'personal/skills/remember' "$tmp/error"
test -L "$links/remember"
rm "$links/remember"
rmdir "$links"

scripts/setup.sh --dry-run
test ! -e .wizzhq/memory && test ! -e "$links" || exit 1
echo legacy > MEMORY.md
scripts/setup.sh
cmp memory.example/user.md .wizzhq/memory/user.md
test ! -e .wizzhq/memory/projects/orbit.md
test ! -e .wizzhq/memory/misc/desk-setup.md
grep -qx legacy MEMORY.md
echo personal >> .wizzhq/memory/user.md
scripts/setup.sh
test -L "$links/remember"
test -L "$links/skillset"
test ! -L "$links/github-memory"
test -L "$links/swarm"
scripts/settings.sh | grep -q 'Memory: local only'
scripts/settings.sh --rules on --dry-run
test ! -e "$CODEX_HOME/AGENTS.md"
scripts/settings.sh --rules on
test "$CODEX_HOME/AGENTS.md" -ef AGENTS.md
scripts/settings.sh --rules off
echo existing > "$CODEX_HOME/AGENTS.md"
if scripts/settings.sh --rules on 2>/dev/null; then exit 1; fi
scripts/settings.sh --rules off
grep -qx existing "$CODEX_HOME/AGENTS.md"
rm "$CODEX_HOME/AGENTS.md"
scripts/settings.sh --rules on
test -d .wizzhq/memory/projects
test -d .wizzhq/memory/misc
test ! -e "$links/design-ui"
test ! -e "$links/test-and-fix"

cp skills/skills.json "$tmp/defaults.json"
scripts/settings.sh --enable design-ui --dry-run
if scripts/settings.sh --enable fake-skill 2>/dev/null; then exit 1; fi
if scripts/settings.sh --enable design-ui --disable design-ui 2>/dev/null; then exit 1; fi
cmp "$tmp/defaults.json" skills/skills.json
scripts/settings.sh --enable design-ui
scripts/update.sh
test "$links/design-ui" -ef skills/design-ui
scripts/settings.sh --disable design-ui
scripts/update.sh
test ! -L "$links/design-ui"
cmp "$tmp/defaults.json" skills/skills.json

# Local workflows need no network and survive a catalog refresh.
scripts/setup.sh --pack workflows
scripts/update.sh
for name in design-ui test-and-fix; do
  test "$links/$name" -ef "skills/$name"
  grep -qx "name: $name" "$links/$name/SKILL.md"
done
scripts/uninstall.sh
test ! -L "$links/design-ui"
test ! -L "$links/test-and-fix"
test ! -L "$CODEX_HOME/AGENTS.md"
test ! -L "$links/github-memory"
test ! -L "$links/swarm"
scripts/setup.sh

mkdir -p "$tmp/source/skills/demo"
git init -q "$tmp/source"
git config --global url."file://$tmp/source".insteadOf https://github.com/example/source.git
for version in one two; do
  echo "$version" > "$tmp/source/skills/demo/SKILL.md"
  git -C "$tmp/source" add .
  git -C "$tmp/source" -c user.name=test -c user.email=test@example.org commit -qm "$version"
  ref=$(git -C "$tmp/source" rev-parse HEAD)
  echo '{"sources":[{"source":"example/source","ref":"'$ref'","skills":[{"name":"demo","path":"skills/demo","enabled":true}]}]}' > skills/skills.json
  scripts/update.sh
  test ! -L "$links/design-ui"
  test ! -L "$links/test-and-fix"
  grep -qx "$version" "$links/demo/SKILL.md"
done
# Packs persist only after a successful setup. Overlapping selections are additive.
python3 - <<'PYTEST'
import json
from pathlib import Path
catalog = Path("skills/skills.json")
data = json.loads(catalog.read_text())
data["sources"][0]["skills"][0]["enabled"] = False
data["packs"] = {"first": ["demo"], "second": ["demo"], "broken": ["missing"]}
catalog.write_text(json.dumps(data))
PYTEST
scripts/update.sh
test ! -L "$links/demo"
cp skills/skills.json "$tmp/before.json"
scripts/setup.sh --pack first --dry-run
test ! -L "$links/demo"
for pack in unknown broken; do
  if scripts/setup.sh --pack "$pack" 2>/dev/null; then exit 1; fi
done
mkdir "$links/demo"
if scripts/setup.sh --pack first 2>/dev/null; then exit 1; fi
rmdir "$links/demo"
cmp "$tmp/before.json" skills/skills.json
scripts/setup.sh --pack first --pack second
test -L "$links/demo"
./setup.sh --pack second --yes > "$tmp/reinstall"
grep -q "4 skills verified" "$tmp/reinstall"
grep -q "Downloads .*none" "$tmp/reinstall"
scripts/update.sh
test -L "$links/demo"
echo '{"sources":[]}' > skills/skills.json
scripts/update.sh
test ! -L "$links/demo"
scripts/uninstall.sh
test ! -L "$links/remember"
test ! -L "$links/skillset"
grep -qx personal .wizzhq/memory/user.md
mkdir "$links/remember"
if scripts/setup.sh; then exit 1; fi
scripts/uninstall.sh
test -d "$links/remember"
echo "Setup checks passed."
