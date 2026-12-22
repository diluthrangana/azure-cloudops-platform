#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export PATH="$HOME/.local/bin:$PATH"
if python3 -c 'import yaml' >/dev/null 2>&1; then
  exec python3 "$root/scripts/check-yaml.py"
fi
ansible_path=$(command -v ansible-playbook) || { echo 'BLOCKED YAML parser/Ansible unavailable'; exit 1; }
python_path=$(head -n 1 "$(readlink -f "$ansible_path")")
python_path=${python_path#\#!}
[[ -x $python_path ]] || { echo 'BLOCKED cannot locate existing Ansible Python'; exit 1; }
exec "$python_path" "$root/scripts/check-yaml.py"
