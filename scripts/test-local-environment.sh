#!/usr/bin/env bash
set -uo pipefail
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=scripts/environment-common.sh
source "$script_dir/environment-common.sh"
init_scratch
# Immutable official Docker hello-world image, reviewed during Phase 02.
image=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["hello"])' "$script_dir/../local-lab/images.lock.json")
run_id="azurecloudops-smoke-${scratch##*.}"
run_id=${run_id,,}
docker_ready=false
cleanup_containers() {
  $docker_ready || return 0
  local name marker
  for name in "$run_id-engine" "$run_id-compose"; do
    marker=$(timeout 10 docker inspect --format '{{index .Config.Labels "com.azurecloudops.smoke"}}' "$name" 2>/dev/null) || continue
    if [[ $marker == "$run_id" ]]; then
      timeout 20 docker rm --force "$name" >/dev/null 2>&1 || status FAIL 'Could not remove an owned smoke-test container'
    fi
  done
}
trap 'cleanup_containers; rm -rf -- "$scratch"' EXIT
run_check Git timeout 15 git --version
run_check 'Azure CLI (no login)' timeout 45 az version --query '"azure-cli"' --output tsv
run_check Terraform timeout 30 terraform version
run_check Python python3 -c 'import sys; assert sys.version_info >= (3, 10); print("python ok")'
run_check Bash bash -c 'set -eu; (( 2 + 2 == 4 ))'
if command -v ansible >/dev/null 2>&1; then
  # An empty private config prevents a current-directory or personal inventory/plugin config.
  : >"$scratch/ansible.cfg"
  run_check 'Ansible localhost ping' env ANSIBLE_CONFIG="$scratch/ansible.cfg" \
    timeout 60 ansible localhost -i localhost, -c local -m ansible.builtin.ping \
    -e ansible_python_interpreter=/usr/bin/python3
else
  status FAIL 'Ansible missing'
fi
for tool in ssh curl wget jq make tree unzip shellcheck dig nslookup traceroute nc ip ss; do
  if command -v "$tool" >/dev/null 2>&1; then status PASS "$tool available"; else status FAIL "$tool missing"; fi
done
run_check 'DNS localhost lookup' getent hosts localhost
run_check 'Loopback interface' ip link show lo
run_check 'TCP loopback exchange' python3 - <<'PY'
import socket, threading
listener = socket.socket()
listener.bind(("127.0.0.1", 0))
listener.listen(1)
listener.settimeout(5)
address = listener.getsockname()
def serve():
    connection, _ = listener.accept()
    with connection:
        connection.sendall(b"azurecloudops")
    listener.close()
worker = threading.Thread(target=serve, daemon=True)
worker.start()
with socket.create_connection(address, timeout=5) as client:
    assert client.recv(64) == b"azurecloudops"
worker.join(timeout=5)
assert not worker.is_alive()
PY
if local_docker; then
  docker_ready=true
  run_check 'Docker Compose version' timeout 30 docker compose version
  run_check 'Disposable hello-world container' timeout 180 docker run --rm --network none \
    --name "$run_id-engine" --label "com.azurecloudops.smoke=$run_id" \
    --read-only --cap-drop ALL --security-opt no-new-privileges "$image"
  cat >"$scratch/compose.yaml" <<YAML
services:
  hello:
    image: $image
    network_mode: none
    read_only: true
    cap_drop: [ALL]
    security_opt: [no-new-privileges:true]
    labels:
      com.azurecloudops.smoke: $run_id
YAML
  run_check 'Docker Compose configuration' docker compose -f "$scratch/compose.yaml" config --quiet
  run_check 'Docker Compose disposable service' timeout 180 docker compose \
    -p "$run_id" -f "$scratch/compose.yaml" run --rm --no-deps --name "$run_id-compose" hello
  cleanup_containers
fi
summary
