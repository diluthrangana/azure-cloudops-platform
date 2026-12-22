#!/usr/bin/env bash
# Shared local checks. Never source a repository .env or print raw failure logs.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
export CHECKPOINT_DISABLE=1
export AZURE_CORE_COLLECT_TELEMETRY=no
export ANSIBLE_NOCOLOR=1
failures=0
warnings=0

status() {
  printf '%-7s %s\n' "$1" "$2"
  case "$1" in
    FAIL|BLOCKED) failures=$((failures + 1)) ;;
    WARN) warnings=$((warnings + 1)) ;;
  esac
}

init_scratch() {
  umask 077
  scratch=$(mktemp -d "${TMPDIR:-/tmp}/azurecloudops-check.XXXXXXXX") || exit 1
  export AZURE_CONFIG_DIR="$scratch/azure"
  export ANSIBLE_LOCAL_TEMP="$scratch/ansible"
  trap 'rm -rf -- "$scratch"' EXIT
}

run_check() {
  local label=$1
  shift
  if "$@" >"$scratch/output" 2>&1; then
    status PASS "$label"
  else
    local result=$?
    status FAIL "$label (exit $result; raw output withheld to protect local details)"
  fi
}

version_check() {
  local label=$1
  shift
  if ! command -v "$1" >/dev/null 2>&1; then
    status FAIL "$label missing"
  elif timeout 45 "$@" >"$scratch/output" 2>&1; then
    local version
    version=$(grep -v -E 'Warning:|site-packages/' "$scratch/output" | grep -m 1 -E '[0-9]+\.[0-9]+' || head -n 1 "$scratch/output")
    status PASS "$label: $version"
  else
    status FAIL "$label version command failed"
  fi
}

local_docker() {
  local endpoint
  if ! command -v docker >/dev/null 2>&1; then
    status BLOCKED 'Docker is not installed'
    return 1
  fi
  # Match Docker precedence: explicit context overrides DOCKER_HOST.
  if [[ -n ${DOCKER_CONTEXT:-} ]]; then
    endpoint=$(timeout 15 docker context inspect "$DOCKER_CONTEXT" --format '{{.Endpoints.docker.Host}}' 2>/dev/null) || {
      status BLOCKED 'Cannot inspect selected Docker context'; return 1;
    }
  elif [[ -n ${DOCKER_HOST:-} ]]; then
    endpoint=$DOCKER_HOST
  else
    endpoint=$(timeout 15 docker context inspect --format '{{.Endpoints.docker.Host}}' 2>/dev/null) || {
      status BLOCKED 'Cannot inspect current Docker context'; return 1;
    }
  fi
  case "$endpoint" in
    unix://*) ;;
    *) status BLOCKED 'Docker endpoint is not a local Unix socket; refusing remote execution'; return 1 ;;
  esac
  # Freeze the local endpoint for this process, even if another terminal changes contexts.
  export DOCKER_HOST="$endpoint"
  unset DOCKER_CONTEXT
  if ! timeout 30 docker info --format '{{.ServerVersion}}' >"$scratch/docker-version" 2>/dev/null; then
    status BLOCKED 'Local Docker daemon is unavailable or socket access is denied'
    return 1
  fi
  status PASS "Local Docker daemon: $(cat "$scratch/docker-version")"
}

check_ssh_key() {
  local key="$HOME/.ssh/azurecloudops_ed25519"
  if [[ ! -f $key || ! -f $key.pub ]]; then
    status BLOCKED 'Dedicated SSH key missing; secure interactive passphrase entry is required'
    return
  fi
  if python3 - "$key" <<'PY'
import base64, os, pathlib, struct, sys
p = pathlib.Path(sys.argv[1])
try:
    if p.is_symlink() or p.parent.is_symlink():
        raise ValueError("symlink")
    if p.stat().st_uid != os.getuid() or p.stat().st_mode & 0o077:
        raise ValueError("private key permissions")
    if p.parent.stat().st_uid != os.getuid() or p.parent.stat().st_mode & 0o077:
        raise ValueError("SSH directory permissions")
    raw = base64.b64decode(b"".join(p.read_bytes().splitlines()[1:-1]), validate=True)
    magic = b"openssh-key-v1\0"
    if not raw.startswith(magic):
        raise ValueError("format")
    offset = len(magic)
    length = struct.unpack(">I", raw[offset:offset+4])[0]
    cipher = raw[offset+4:offset+4+length]
    if not cipher or cipher == b"none":
        raise ValueError("unencrypted key")
except Exception:
    sys.exit(1)
PY
  then
    local fingerprint
    if fingerprint=$(ssh-keygen -lf "$key.pub" -E sha256 2>/dev/null) && [[ $fingerprint == *'(ED25519)' ]]; then
      # Print only the public fingerprint and type, never a key or identifying comment.
      status PASS "Encrypted SSH key; public fingerprint $(awk '{print $2}' <<<"$fingerprint") (ED25519)"
    else
      status FAIL 'SSH public key is invalid or is not Ed25519'
    fi
  else
    status FAIL 'SSH key is unencrypted, unsupported, or has unsafe ownership/permissions'
  fi
}

summary() {
  printf '\nResults: %s failure/blocker(s), %s warning(s).\n' "$failures" "$warnings"
  (( failures == 0 ))
}
