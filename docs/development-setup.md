# Development environment

Environment inspected and reused on 2026-12-21: Windows with Ubuntu 24.04.4 WSL2; checkout remains `D:\Projects\azure-cloudops-platform` (`/mnt/d/Projects/azure-cloudops-platform`). No repository migration, Docker replacement, unrelated package removal or global trust/firewall change was performed.

Observed tools: Terraform 1.17.3, Azure CLI 2.94.1, Docker Engine 29.10.2, Compose 2.40.3, Python 3.12.3, Git 2.43.0, ShellCheck 0.9.0, pipx 1.4.3 and OpenSSH 9.6p1. Existing Ansible/ansible-lint pipx installations were reused. They emit a dependency deprecation warning while syntax/lint can still pass; the warning is not hidden. Scanners downloaded into ignored workspace storage from official releases: TFLint 0.66.0, Gitleaks 8.30.1 and Trivy 0.77.0, with published SHA-256 verification. Detached scanner signatures were not independently verified.

```bash
make setup
make doctor
make lint-shell
make test-local
```

`make setup` reuses working installations. Its observed exit was nonzero solely for the absent dedicated SSH key. `make doctor` likewise correctly reports **BLOCKED** for `~/.ssh/azurecloudops_ed25519`; the key must be created in a private interactive terminal with a non-empty passphrase. No unattended key or chat passphrase was substituted. This blocker does not prevent local Compose or Terraform mock tests and does not establish Azure readiness.

All other mandatory tool discoveries and local Docker access passed the initial doctor run. Linux home holds generated credentials and private runtime state; the Windows-mounted repository holds source only. Image manifest digests are committed in `local-lab/images.lock.json`; Linux amd64 Python wheels are pinned with hashes. First image downloads can be slow; the first full Compose startup reached a 900-second download timeout, which is recorded as a failed attempt rather than a runtime pass. Subsequent results appear in [evidence](evidence/README.md).

Normal package installation must use signed official sources and preserve unrelated configuration. Existing setup scripts verify vendor signing-key fingerprints. Elevated operations need the normal execution interface's approval; never bypass sudo/UAC or execution policy. No new system package installation was necessary for the core tools in this session. No Azure authentication was performed.

Checkov 3.4.15 was subsequently installed into a per-user pipx environment from official PyPI. It executed with 109 passed and 13 failed checks; review [findings](security/scan-findings.md). Reused Ansible versions are core 2.21.7 and ansible-lint 26.11.1. The final doctor rerun still reported exactly one blocker (the SSH key) and two warnings (Windows-mounted checkout and local-only verification scope).

See [local deployment](deployment/local-deployment.md) for the demo and [environment troubleshooting](runbooks/environment-troubleshooting.md) for setup failures. Actual final outcomes and remaining work are maintained in [implementation status](implementation-status.md).
