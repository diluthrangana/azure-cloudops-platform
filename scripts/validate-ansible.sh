#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export PATH="$HOME/.local/bin:$PATH"
export ANSIBLE_CONFIG="$root/ansible/ansible.cfg"
cd "$root"
ansible-playbook -i ansible/inventory/hosts.example.yml ansible/playbooks/site.yml --syntax-check
ansible-lint ansible/playbooks/site.yml
