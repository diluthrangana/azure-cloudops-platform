#!/usr/bin/env bash
# Ubuntu package setup only. No Azure authentication or resource operations.
set -uo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=scripts/environment-common.sh
source "$script_dir/environment-common.sh"
init_scratch
system_only=false
create_key=false
for argument in "$@"; do
  case "$argument" in
    --system-only) system_only=true ;;
    --ssh-key) create_key=true ;;
    --help) printf '%s\n' 'Usage: setup-environment.sh [--system-only] [--ssh-key]' 'Ubuntu 22.04/24.04. Reuses tools. SSH generation requires a private interactive terminal.'; exit 0 ;;
    *) status FAIL "Unknown argument: $argument"; exit 2 ;;
  esac
done
if [[ $(uname -s) != Linux || ! -r /etc/os-release ]]; then
  status BLOCKED 'Use Ubuntu Linux; on Windows run scripts/setup-environment.ps1'
  exit 1
fi
# shellcheck source=/dev/null
source /etc/os-release
if [[ ${ID:-} != ubuntu || ! ${VERSION_ID:-} =~ ^(22\.04|24\.04)$ ]]; then
  status BLOCKED 'Automatic installation supports Ubuntu 22.04 and 24.04 only; existing tools are preserved'
  exit 1
fi

as_root() {
  if (( EUID == 0 )); then
    "$@"
  elif sudo -n true 2>/dev/null; then
    sudo -n "$@"
  else
    status BLOCKED 'Package installation requires sudo authentication or explicitly approved WSL root execution'
    return 1
  fi
}

install_packages() {
  local package
  local missing=()
  for package in "$@"; do
    if [[ $(dpkg-query -W -f='${Status}' "$package" 2>/dev/null) != 'install ok installed' ]]; then
      missing+=("$package")
    fi
  done
  if (( ${#missing[@]} == 0 )); then return 0; fi
  as_root apt-get -o Acquire::Retries=2 -o Acquire::http::Timeout=45 \
    -o Acquire::https::Timeout=45 update || return 1
  as_root env DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::Retries=2 \
    -o Acquire::http::Timeout=45 -o Acquire::https::Timeout=45 install --yes --no-remove "${missing[@]}"
}

add_source() {
  local name=$1 url=$2 fingerprint=$3 repository=$4 component=$5
  local key="/etc/apt/keyrings/azurecloudops-$name.asc"
  local source_file="/etc/apt/sources.list.d/azurecloudops-$name.list"
  local expected architecture
  architecture=$(dpkg --print-architecture) || return 1
  expected="deb [arch=$architecture signed-by=$key] $repository $VERSION_CODENAME $component"
  # Preserve unmanaged source configurations; never overwrite or bypass their trust controls.
  if grep -RqsF "$repository" /etc/apt/sources.list /etc/apt/sources.list.d 2>/dev/null && [[ ! -f $source_file ]]; then
    status BLOCKED "$name already has an unmanaged package source; review it before adding another"
    return 1
  fi
  if [[ -f $source_file ]]; then
    [[ $(cat "$source_file") == "$expected" ]] || { status BLOCKED "$name source differs; preserved"; return 1; }
  fi
  curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
    --connect-timeout 20 --max-time 120 "$url" -o "$scratch/$name.asc" || return 1
  local actual
  actual=$(gpg --batch --homedir "$scratch" --show-keys --with-colons "$scratch/$name.asc" 2>/dev/null |
    awk -F: '$1=="fpr" {print $10; exit}')
  if [[ $actual != "$fingerprint" ]]; then
    status BLOCKED "$name signing key fingerprint mismatch; trust was not changed"
    return 1
  fi
  as_root install -d -m 0755 /etc/apt/keyrings || return 1
  if [[ -f $key ]] && ! cmp -s "$key" "$scratch/$name.asc"; then
    status BLOCKED "$name key file differs; review key rotation before replacing it"
    return 1
  fi
  [[ -f $key ]] || as_root install -m 0644 "$scratch/$name.asc" "$key" || return 1
  printf '%s\n' "$expected" >"$scratch/$name.list"
  [[ -f $source_file ]] || as_root install -m 0644 "$scratch/$name.list" "$source_file" || return 1
}

base=(ca-certificates gnupg python3-venv)
# Map missing commands to Ubuntu packages, preserving existing alternative installs.
for pair in git:git python3:python3 pipx:pipx ssh:openssh-client curl:curl wget:wget jq:jq make:make tree:tree unzip:unzip shellcheck:shellcheck dig:dnsutils traceroute:traceroute nc:netcat-openbsd ip:iproute2; do
  command -v "${pair%%:*}" >/dev/null 2>&1 || base+=("${pair#*:}")
done
if install_packages "${base[@]}"; then status PASS 'Ubuntu dependencies available'; else status FAIL 'Ubuntu dependency installation failed'; fi

if command -v az >/dev/null 2>&1; then
  status PASS 'Existing Azure CLI reused'
elif add_source microsoft https://packages.microsoft.com/keys/microsoft.asc \
  BC528686B50D79E339D3721CEB3E94ADBE1229CF https://packages.microsoft.com/repos/azure-cli/ main &&
  install_packages azure-cli; then
  status PASS 'Azure CLI installed from Microsoft signed APT repository'
else
  status FAIL 'Azure CLI installation incomplete'
fi

if command -v terraform >/dev/null 2>&1; then
  status PASS 'Existing Terraform reused'
elif add_source hashicorp https://apt.releases.hashicorp.com/gpg \
  D55C0D1AC78A8D8126CB631CFC9CA96ACA026560 https://apt.releases.hashicorp.com main &&
  install_packages terraform; then
  status PASS 'Terraform installed from HashiCorp signed APT repository'
else
  status FAIL 'Terraform installation incomplete'
fi

if command -v docker >/dev/null 2>&1; then
  status PASS 'Existing Docker reused; no second engine installed'
  if ! docker compose version >/dev/null 2>&1; then
    status BLOCKED 'Existing Docker lacks Compose; review its installation source before adding a plugin'
  fi
elif [[ -d /mnt/wsl/docker-desktop || -e '/mnt/c/Program Files/Docker/Docker/Docker Desktop.exe' || ${AZURECLOUDOPS_DOCKER_DESKTOP:-0} == 1 ]]; then
  status BLOCKED 'Docker Desktop exists; enable Ubuntu WSL integration instead of installing a duplicate engine'
elif dpkg-query -W -f='${Status}' docker.io containerd runc podman-docker 2>/dev/null | grep -q 'install ok installed'; then
  status BLOCKED 'Existing container runtime packages detected; preserved for manual compatibility review'
elif add_source docker https://download.docker.com/linux/ubuntu/gpg \
  9DC858229FC7DD38854AE2D88D81803C0EBFCD88 https://download.docker.com/linux/ubuntu stable &&
  install_packages docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin; then
  status PASS 'Docker Engine and Compose installed from Docker signed APT repository'
  if [[ $(ps -p 1 -o comm=) == systemd ]]; then
    as_root systemctl start docker || status BLOCKED 'Docker service could not be started'
  else
    status BLOCKED 'Docker requires a service manager; no WSL restart or system reconfiguration was attempted'
  fi
else
  status FAIL 'Docker installation incomplete'
fi

if $system_only; then
  status WARN 'System-only run: per-user Ansible and SSH checks are deferred'
  summary
  exit $?
fi
if (( EUID == 0 )); then
  status BLOCKED 'Run per-user setup as the ordinary Linux user, not root'
  summary
  exit $?
fi
if command -v pipx >/dev/null 2>&1; then
  for package in ansible ansible-lint; do
    if command -v "$package" >/dev/null 2>&1; then
      status PASS "Existing $package reused"
    elif PIP_CONFIG_FILE=/dev/null PIP_INDEX_URL=https://pypi.org/simple \
      PIP_EXTRA_INDEX_URL='' PIP_TRUSTED_HOST='' pipx install --include-deps "$package"; then
      status PASS "$package installed in an isolated per-user pipx environment"
    else
      status FAIL "$package installation failed"
    fi
  done
else
  status BLOCKED 'pipx unavailable; per-user Ansible installation deferred'
fi

key="$HOME/.ssh/azurecloudops_ed25519"
if $create_key && [[ ! -e $key && ! -e $key.pub ]]; then
  if [[ -t 0 && -t 1 ]]; then
    install -d -m 0700 "$HOME/.ssh"
    printf '%s\n' 'Enter a NON-EMPTY passphrase in the local ssh-keygen prompt. Never send it in chat.'
    ssh-keygen -t ed25519 -a 100 -f "$key" -C azurecloudops || status FAIL 'SSH key generation did not complete'
    [[ ! -f $key ]] || chmod 0600 "$key"
    [[ ! -f $key.pub ]] || chmod 0644 "$key.pub"
  else
    status BLOCKED 'SSH key generation needs a private interactive terminal'
  fi
fi
check_ssh_key
local_docker || true
summary
