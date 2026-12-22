#!/usr/bin/env python3
"""Bounded, local-only operations for the fixed project-owned Compose lab."""
import argparse
from contextlib import contextmanager
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "azurecloudops-local"
RUNTIME = Path.home() / ".local/share/azurecloudops" / hashlib.sha256(str(ROOT).encode()).hexdigest()[:12]
LOCK = json.loads((ROOT / "local-lab/images.lock.json").read_text())
ENV = {**os.environ, **{f"{key.upper()}_IMAGE": value for key, value in LOCK.items()},
       "ACOPS_RUNTIME_DIR": str(RUNTIME), "ACOPS_CHECKOUT_ID": RUNTIME.name}
COMPOSE = ["docker", "compose", "--project-name", PROJECT, "--project-directory",
           str(ROOT / "local-lab"), "-f", str(ROOT / "local-lab/compose.yaml")]


def run(args, *, data=None, timeout=120, check=True):
    try:
        result = subprocess.run(args, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                timeout=timeout, env=ENV, cwd=ROOT)
    except subprocess.TimeoutExpired as error:
        if RUNTIME.exists():
            private_write(RUNTIME / "last-error.log", error.stderr or b"Command timed out")
        raise RuntimeError(f"{Path(args[0]).name} timed out after {timeout}s; private last-error.log") from None
    if check and result.returncode:
        # Retain diagnostic output privately; never echo credentials or raw inventory.
        if RUNTIME.exists():
            private_write(RUNTIME / "last-error.log", result.stderr)
        raise RuntimeError(f"{Path(args[0]).name} failed (exit {result.returncode}); private last-error.log")
    return result


def compose(*args, **kwargs):
    return run(COMPOSE + list(args), **kwargs)


def private_write(path, content, mode=0o600):
    if path.is_symlink():
        raise RuntimeError("Refusing a symlink in private runtime")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    with os.fdopen(descriptor, "wb") as stream:
        stream.write(content if isinstance(content, bytes) else content.encode())
    path.chmod(mode)


def guard():
    if sys.platform != "linux":
        raise RuntimeError("Run from Ubuntu/WSL")
    if os.getenv("DOCKER_CONTEXT"):
        endpoint = run(["docker", "context", "inspect", os.environ["DOCKER_CONTEXT"],
                        "--format", "{{.Endpoints.docker.Host}}"], timeout=15).stdout.decode().strip()
    elif os.getenv("DOCKER_HOST"):
        endpoint = os.environ["DOCKER_HOST"]
    else:
        endpoint = run(["docker", "context", "inspect", "--format",
                        "{{.Endpoints.docker.Host}}"], timeout=15).stdout.decode().strip()
    if not endpoint.startswith("unix://"):
        raise RuntimeError("Remote Docker endpoint refused")
    ENV.pop("DOCKER_CONTEXT", None)
    ENV["DOCKER_HOST"] = endpoint
    run(["docker", "info", "--format", "{{.ServerVersion}}"], timeout=20)
    # Reject an existing project owned by another checkout or user configuration.
    ids = run(["docker", "ps", "-aq", "--filter", f"label=com.docker.compose.project={PROJECT}"]).stdout.split()
    for container in ids:
        info = json.loads(run(["docker", "inspect", container.decode()]).stdout)[0]
        labels = info["Config"]["Labels"]
        if labels.get("com.azurecloudops.owner") != "local-lab" or labels.get(
                "com.docker.compose.project.working_dir") != str(ROOT / "local-lab"):
            raise RuntimeError("Existing Compose project has different ownership; preserved")
    for kind, names in (("volume", ("a-data", "b-data")),
                        ("network", ("edge", "operator", "management", "a-front", "a-data", "b-front", "b-data"))):
        for name in names:
            found = run(["docker", kind, "inspect", f"{PROJECT}_{name}"], check=False, timeout=15)
            if found.returncode == 0:
                labels = json.loads(found.stdout)[0].get("Labels") or {}
                if labels.get("com.azurecloudops.owner") != "local-lab" or labels.get(
                        "com.azurecloudops.checkout") != RUNTIME.name:
                    raise RuntimeError(f"Existing {kind} belongs to another configuration; preserved")


def prepare():
    os.umask(0o077)
    if not RUNTIME.resolve().is_relative_to(Path.home().resolve()):
        raise RuntimeError("Runtime must remain inside Linux home")
    for directory in (RUNTIME, RUNTIME / "secrets", RUNTIME / "tls", RUNTIME / "backups", RUNTIME / "telemetry"):
        if directory.is_symlink():
            raise RuntimeError("Symlink runtime directory refused")
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        if directory.stat().st_uid != os.getuid() or directory.stat().st_mode & 0o077:
            raise RuntimeError("Unsafe runtime directory ownership/permissions")
    for client in ("a", "b"):
        path = RUNTIME / "telemetry" / f"backup-{client}.json"
        if not path.exists():
            private_write(path, json.dumps({"success": None, "attempted_at": 0, "operation": "none"}), mode=0o644)
        elif path.is_symlink() or not path.is_file() or path.stat().st_uid != os.getuid():
            raise RuntimeError("Unsafe telemetry path")
        else:
            path.chmod(0o644)
    for name in ("db-a-admin", "db-b-admin", "db-a-app", "db-b-app", "grafana-password"):
        path = RUNTIME / "secrets" / name
        if not path.exists():
            # File readable by explicitly authorized container UIDs; parent remains 0700.
            private_write(path, secrets.token_urlsafe(36) + "\n", mode=0o444)
        elif path.is_symlink() or not path.is_file() or path.stat().st_uid != os.getuid():
            raise RuntimeError("Unsafe existing secret path; preserved")
    cert = RUNTIME / "tls/server.crt"
    key = RUNTIME / "tls/server.key"
    if not cert.exists() and not key.exists():
        run(["openssl", "req", "-x509", "-newkey", "rsa:3072", "-sha256", "-nodes",
             "-days", "7", "-subj", "/CN=client-a.localhost", "-addext",
             "subjectAltName=DNS:client-a.localhost,DNS:localhost,IP:127.0.0.1",
             "-keyout", str(key), "-out", str(cert)])
        key.chmod(0o444)
        cert.chmod(0o444)
    if not cert.exists() or not key.exists():
        raise RuntimeError("Incomplete TLS material preserved for review")
    run(["openssl", "x509", "-in", str(cert), "-noout", "-checkend", "60"])


def request(path, host="client-a.localhost", method="GET", data=None):
    context = ssl.create_default_context(cafile=str(RUNTIME / "tls/server.crt"))
    req = urllib.request.Request("https://127.0.0.1:8443" + path,
                                 headers={"Host": host, "Content-Type": "application/json"},
                                 method=method, data=data)
    try:
        with urllib.request.urlopen(req, context=context, timeout=8) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.read()


def app_exec(service, code):
    return compose("exec", "-T", service, "python", "-c", code, timeout=30).stdout.decode().strip()


def inspect(service):
    container = compose("ps", "-q", service).stdout.decode().strip()
    if not container:
        raise RuntimeError(f"Missing service {service}")
    return json.loads(run(["docker", "inspect", container]).stdout)[0]


def wait_ready(service):
    deadline = time.monotonic() + 100
    while time.monotonic() < deadline:
        info = inspect(service)
        if info["State"].get("Health", {}).get("Status") == "healthy":
            return
        time.sleep(2)
    raise RuntimeError(f"Timed out waiting for {service}")


def up():
    prepare()
    # Check ports unless already owned by this lab.
    if not compose("ps", "-q").stdout.strip():
        for port in (8443, 9090, 3000):
            with socket.socket() as listener:
                listener.bind(("127.0.0.1", port))
    compose("config", "--quiet")
    print("Building/pulling digest-pinned images; first run requires network and disk space.", flush=True)
    compose("up", "-d", "--build", "--wait", "--wait-timeout", "180", timeout=1800)
    # Refresh file-mounted configuration and upstream addresses after app recreation.
    for gateway in ("gateway", "private-gateway"):
        compose("exec", "-T", gateway, "nginx", "-t")
        compose("exec", "-T", gateway, "nginx", "-s", "reload")
    health()
    compose("kill", "-s", "SIGHUP", "prometheus")


def health():
    for service in ("app-a-1", "app-a-2", "app-b", "db-a", "db-b"):
        info = inspect(service)
        if info["State"].get("Health", {}).get("Status") != "healthy":
            raise RuntimeError(f"Unhealthy service {service}")
        print(f"PASS {service} healthy")
    assert request("/ready")[0] == 200, "Public readiness"
    for url in ("http://127.0.0.1:9090/-/ready", "http://127.0.0.1:3000/api/health"):
        deadline = time.monotonic() + 60
        while True:
            try:
                with urllib.request.urlopen(url, timeout=5) as response:
                    if response.status == 200:
                        break
            except (OSError, urllib.error.URLError):
                pass
            if time.monotonic() >= deadline:
                raise RuntimeError("Monitoring endpoint did not become ready within 60 seconds")
            time.sleep(2)
    print("PASS TLS gateway, Prometheus and Grafana respond")


def wait_alert(name, expected=True):
    deadline = time.monotonic() + 90
    while time.monotonic() < deadline:
        with urllib.request.urlopen("http://127.0.0.1:9090/api/v1/alerts", timeout=5) as response:
            alerts = json.load(response)["data"]["alerts"]
        firing = any(item["labels"].get("alertname") == name and item["state"] == "firing" for item in alerts)
        if firing == expected:
            return
        time.sleep(3)
    raise RuntimeError(f"Alert {name} did not reach expected firing state {expected}")


@contextmanager
def backup_attempt(client, operation):
    path = RUNTIME / "telemetry" / f"backup-{client}.json"

    def record(success):
        private_write(path, json.dumps({"success": success, "attempted_at": time.time(),
                                        "operation": operation}), mode=0o644)

    record(None)
    try:
        yield
    except Exception:
        record(False)
        raise
    else:
        record(True)


def backup(client="a"):
    if client not in ("a", "b"):
        raise ValueError("Unknown client")
    prepare()
    with backup_attempt(client, "backup"):
        return create_backup(client)


def create_backup(client):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = RUNTIME / "backups" / f"client-{client}-{stamp}.backup"
    dump = compose("exec", "-T", f"db-{client}", "pg_dump", "-U", "postgres", "-d",
                   "workload", "-Fc", "--no-owner", "--no-acl", timeout=60).stdout
    if not dump.startswith(b"PGDMP"):
        raise RuntimeError("Invalid dump header")
    encrypted = backup_crypto("encrypt", dump)
    private_write(target, encrypted)
    manifest = {"file": target.name, "client": client, "sha256": hashlib.sha256(encrypted).hexdigest(),
                "created_utc": stamp, "bytes": len(encrypted), "profile": "local", "format": "fernet-pgdump"}
    private_write(target.with_suffix(".json"), json.dumps(manifest, indent=2) + "\n")
    # Bound retention to seven known project backups for this synthetic client.
    for old in sorted((RUNTIME / "backups").glob(f"client-{client}-*.json"))[:-7]:
        record = json.loads(old.read_text())
        owned = old.with_suffix(".backup")
        if record.get("profile") == "local" and record.get("file") == owned.name:
            owned.unlink(missing_ok=True)
            old.unlink()
    print(f"PASS backup client-{client}: compressed/encrypted dump and SHA-256 manifest")
    return target


def backup_crypto(operation, content):
    # Reuse the mandatory Ansible environment's established cryptography package.
    executable = shutil.which("ansible-playbook") or str(Path.home() / ".local/bin/ansible-playbook")
    header = Path(executable).resolve().read_text().splitlines()[0]
    interpreter = header.removeprefix("#!")
    if not header.startswith("#!/") or not Path(interpreter).is_file():
        raise RuntimeError("Cannot locate the existing Ansible Python for backup encryption")
    return run([interpreter, str(ROOT / "scripts/backup-crypto.py"), operation,
                str(RUNTIME / "secrets/backup-fernet.key")], data=content, timeout=20).stdout


def verify_backup(target):
    target = target.resolve()
    if target.parent != (RUNTIME / "backups").resolve():
        raise RuntimeError("Only owned local backups accepted")
    manifest = json.loads(target.with_suffix(".json").read_text())
    client = manifest.get("client")
    if client not in ("a", "b"):
        raise RuntimeError("Unknown backup client")
    with backup_attempt(client, "verify"):
        return verified_dump(target)


def verified_dump(target):
    target = target.resolve()
    if target.parent != (RUNTIME / "backups").resolve():
        raise RuntimeError("Only owned local backups accepted")
    manifest = json.loads(target.with_suffix(".json").read_text())
    content = target.read_bytes()
    if manifest.get("file") != target.name or manifest.get("profile") != "local":
        raise RuntimeError("Backup manifest ownership mismatch")
    if hashlib.sha256(content).hexdigest() != manifest["sha256"] or manifest.get("format") != "fernet-pgdump":
        raise RuntimeError("Backup checksum/header verification failed")
    dump = backup_crypto("decrypt", content)
    if not dump.startswith(b"PGDMP"):
        raise RuntimeError("Decrypted dump header verification failed")
    return dump


def recovery():
    marker = "restore_" + secrets.token_hex(6)
    app_exec("app-a-1", f"import app; app.create_record(app.Record(key={marker!r},value='synthetic-recovery'))")
    target = backup("a")
    dump = verify_backup(target)
    database = "restore_" + secrets.token_hex(6)
    begin = time.monotonic()
    compose("exec", "-T", "db-a", "createdb", "-U", "postgres", database)
    try:
        compose("exec", "-T", "db-a", "pg_restore", "-U", "postgres", "-d", database,
                "--exit-on-error", "--no-owner", "--no-acl", data=dump, timeout=60)
        query = f"SELECT count(*) FROM records WHERE key='{marker}' AND value='synthetic-recovery';"
        count = compose("exec", "-T", "db-a", "psql", "-U", "postgres", "-d", database,
                        "-tAc", query).stdout.strip()
        assert count == b"1", "Restored record mismatch"
        original = compose("exec", "-T", "db-a", "psql", "-U", "postgres", "-d", "workload",
                           "-tAc", "SELECT key,value FROM records ORDER BY key;").stdout
        restored = compose("exec", "-T", "db-a", "psql", "-U", "postgres", "-d", database,
                           "-tAc", "SELECT key,value FROM records ORDER BY key;").stdout
        assert original == restored, "Restored table contents differ"
        privileges = compose("exec", "-T", "db-a", "psql", "-U", "postgres", "-d", database,
                             "-tAc", "SELECT has_table_privilege('workload','records','SELECT');").stdout.strip()
        assert privileges == b"f", "Disposable restore leaked access to the application role"
        seconds = round(time.monotonic() - begin, 3)
        print(f"PASS isolated restore: schema and all records match; elapsed_seconds={seconds}")
        print("PASS observed data loss: zero records in this controlled snapshot test; scheduled RPO unmeasured")
    finally:
        # Only the generated disposable database can be dropped.
        compose("exec", "-T", "db-a", "dropdb", "-U", "postgres", database)
    compose("up", "-d", "--no-deps", "--force-recreate", "app-a-1")
    wait_ready("app-a-1")
    assert marker in app_exec("app-a-1", "import app,json; print(json.dumps(app.records()))")
    compose("exec", "-T", "gateway", "nginx", "-s", "reload")
    print("PASS recreated application retains database record; disposable restore DB removed")


def failover():
    instances = {json.loads(request("/api/instance")[1])["instance"] for _ in range(12)}
    assert instances == {"a-1", "a-2"}, f"Distribution mismatch: {instances}"
    print("PASS round-robin observes both Client A backends")
    compose("stop", "-t", "5", "app-a-1")
    try:
        for _ in range(8):
            code, body = request("/api/instance")
            assert code == 200 and json.loads(body)["instance"] == "a-2"
        print("PASS eight requests served by healthy backend during controlled failure")
    finally:
        compose("start", "app-a-1")
        wait_ready("app-a-1")
    time.sleep(4)
    # Re-resolve upstream addresses after an app recreation.
    compose("exec", "-T", "gateway", "nginx", "-s", "reload")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["up", "down", "reset", "status", "health", "test",
                                          "failover", "backup", "restore-test", "logs", "config"])
    parser.add_argument("--confirm", default="")
    args = parser.parse_args()
    guard()
    if args.action == "up":
        up()
    elif args.action == "down":
        compose("down", "--timeout", "15")
        print("PASS owned containers/networks removed; data volumes and private runtime retained")
    elif args.action == "reset":
        if args.confirm != "DELETE-LOCAL-SYNTHETIC-DATA":
            raise RuntimeError("Reset requires --confirm DELETE-LOCAL-SYNTHETIC-DATA")
        compose("down", "--volumes", "--timeout", "15")
        print("PASS owned Compose data volumes removed; backup and secret files retained")
    elif args.action == "status":
        print(compose("ps", "--format", "table").stdout.decode())
    elif args.action == "config":
        prepare()
        compose("config", "--quiet")
        print("PASS Compose configuration")
    elif args.action == "logs":
        prepare()
        private_write(RUNTIME / "services.log", compose("logs", "--tail", "100", "--no-color").stdout)
        print("Logs saved privately in runtime/services.log; review before sharing")
    elif args.action == "backup":
        backup("a")
        backup("b")
    elif args.action == "restore-test":
        recovery()
    elif args.action == "failover":
        failover()
    elif args.action == "health":
        health()
    else:
        result = run([sys.executable, "tests/integration/local_test.py"], timeout=300, check=False)
        print(result.stdout.decode())
        print(result.stderr.decode())
        if RUNTIME.is_dir() and not RUNTIME.is_symlink() and RUNTIME.stat().st_uid == os.getuid():
            private_write(RUNTIME / "latest-integration.json", json.dumps({
                "command": "make local-test", "observed_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "outcome": "PASS" if result.returncode == 0 else "FAIL", "exit_code": result.returncode,
                "scope": "Local integration suite; not Azure or all security tests"}, indent=2) + "\n")
        if result.returncode:
            raise RuntimeError("Local integration tests failed")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, AssertionError, OSError, subprocess.SubprocessError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        sys.exit(1)
