#!/usr/bin/env bash
set -eu
for tool in python3 git; do
  command -v "$tool" >/dev/null || { echo "WIZZHQ needs $tool on this machine." >&2; exit 1; }
done
python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || {
  echo "WIZZHQ needs Python 3.9 or newer." >&2
  exit 1
}
exec python3 -B "$(dirname "$0")/scripts/install.py" "$@"
