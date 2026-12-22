#!/usr/bin/env bash
set -uo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=scripts/environment-common.sh
source "$script_dir/environment-common.sh"
init_scratch
if [[ $(uname -s) != Linux ]]; then
  status BLOCKED 'Run doctor in Ubuntu Linux or WSL2'
  exit 1
fi
status PASS "Linux architecture: $(uname -m)"
version_check Bash bash --version
version_check Git git --version
version_check 'Azure CLI' az version --query '"azure-cli"' --output tsv
version_check Terraform terraform version
version_check Ansible ansible --version
version_check Docker docker --version
version_check 'Docker Compose' docker compose version
version_check Python python3 --version
version_check pipx pipx --version
version_check OpenSSH ssh -V
version_check curl curl --version
version_check wget wget --version
version_check jq jq --version
version_check make make --version
version_check tree tree --version
version_check unzip unzip -v
version_check ShellCheck shellcheck --version
version_check DNS dig -v
version_check traceroute traceroute --version
version_check 'IP utilities' ip -Version
if command -v nc >/dev/null 2>&1 && nc -h >"$scratch/nc" 2>&1; then
  status PASS "netcat: $(head -n 1 "$scratch/nc")"
elif command -v nc >/dev/null 2>&1 && grep -q 'OpenBSD netcat' "$scratch/nc"; then
  status PASS "netcat: $(head -n 1 "$scratch/nc")"
else
  status FAIL 'netcat unavailable or unsupported'
fi
local_docker || true
check_ssh_key
if [[ $(pwd -P) == /mnt/* ]]; then
  status WARN 'Repository is on a Windows mount; keep secrets and Python environments in Linux home'
fi
status WARN 'Local checks do not validate Azure access, architecture, or cloud cost coverage'
summary
