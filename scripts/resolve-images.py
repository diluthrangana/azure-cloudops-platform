"""Resolve reviewed official image channels to immutable manifest digests.

Maintenance command only; normal startup never updates the dependency lock.
"""
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = {
    "python": "library/python:3.12-slim-bookworm",
    "postgres": "library/postgres:17-bookworm",
    "nginx": "library/nginx:stable-alpine",
    "prometheus": "prom/prometheus:v3.17.0",
    "grafana": "grafana/grafana:13.4.0",
    "hello": "library/hello-world:latest",
}


def resolve(reference):
    repository, tag = reference.split(":")
    url = f"https://auth.docker.io/token?service=registry.docker.io&scope=repository:{repository}:pull"
    with urllib.request.urlopen(url, timeout=30) as response:
        token = json.load(response)["token"]
    request = urllib.request.Request(
        f"https://registry-1.docker.io/v2/{repository}/manifests/{tag}",
        headers={"Authorization": f"Bearer {token}", "Accept":
                 "application/vnd.oci.image.index.v1+json,application/vnd.docker.distribution.manifest.list.v2+json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        digest = response.headers["Docker-Content-Digest"]
    return f"{reference}@{digest}"


if __name__ == "__main__":
    locked = {name: resolve(ref) for name, ref in CHANNELS.items()}
    target = ROOT / "local-lab/images.lock.json"
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(locked, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Resolved six official image manifests; review changes before committing.")
