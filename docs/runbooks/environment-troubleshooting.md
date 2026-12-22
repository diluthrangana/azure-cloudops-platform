# Development environment troubleshooting

This runbook covers Phase 02 local tooling. It does not authorize Azure login, provisioning, subscription changes, or resource deletion. Use [development setup](../development-setup.md) for the actual completion matrix and installed versions.

## Start with the right environment

Run `make doctor`, `make lint-shell`, and `make test-local` in the existing Ubuntu WSL2 distribution. Windows PowerShell is the launcher; Linux is the execution environment. Do not copy or relocate the checkout to fix a tool problem without first reviewing uncommitted changes.

Doctor distinguishes PASS, WARN, FAIL, and BLOCKED. Missing mandatory tools, an inaccessible Docker daemon, and a missing or unsafe dedicated SSH key produce a non-zero exit. Warnings about a Windows-mounted workspace do not prevent independent smoke tests.

| Symptom | Diagnosis and response |
| --- | --- |
| WSL reports access denied | The agent sandbox may block WSL service access. Request execution-interface approval; do not reinstall WSL or alter system ACLs. |
| WSL is absent or only WSL1 exists | Installation/conversion can require Windows administrator approval and a restart. Preserve existing distributions and report the prerequisite instead of converting silently. |
| `sudo -n` requires a password | Use a private interactive sudo prompt, or an explicitly approved `-SystemOnly -AsWslRoot` launcher run. Never collect a sudo password in chat or change sudoers. |
| Windows path loses backslashes | The PowerShell launcher converts the repository path to forward slashes before passing it to `wslpath`. Keep paths as arguments rather than constructing shell expressions. |
| Package source or fingerprint mismatch | Stop that installation and verify current vendor documentation. Preserve existing key/source files; never use unauthenticated APT, insecure TLS, or an unreviewed replacement fingerprint. |
| APT lock is held | Wait for the existing package operation. Do not delete lock files or terminate unrelated package managers. |
| Network downloads time out | Check DNS/proxy/network policy privately and retry the idempotent setup. Do not disable certificate verification. Downloads use bounded timeouts and retries where supported. |
| Ansible missing after installation | Scripts add `~/.local/bin` to their process PATH. Reopen the Linux login shell if using Ansible directly; keep pipx environments in Linux home. |
| Docker Desktop exists but CLI is unavailable in Ubuntu | Enable integration for the existing distribution through Desktop's supported settings. Do not install a second engine or rewrite Desktop configuration files blindly. |
| Docker socket permission denied | Inspect daemon state and existing group/session membership. Docker-group access is root-equivalent; do not make the socket world-writable or add users silently. |
| Local Docker daemon is stopped | For the selected native Engine, inspect `systemctl status docker` and request approval before `sudo systemctl start docker`. Do not start another daemon over its data directory. |
| Doctor rejects a Docker endpoint | A TCP/SSH/remote context is outside the local-only smoke-test scope. Select an existing local Unix-socket context explicitly; do not override a remote context silently. |
| Container image pull fails | Verify network access and the reviewed official image digest. Do not replace it with an arbitrary third-party image or authenticate to a paid registry. |
| SSH key is missing | Secure interactive passphrase entry is required. Run `bash scripts/setup-environment.sh --ssh-key` in a private local terminal; enter a non-empty passphrase, never in chat. |
| SSH permissions or encryption check fails | Inspect ownership/modes without printing the key. Expected Linux modes are 700 for `~/.ssh` and 600 for the dedicated private key. Correct only the intended key; do not overwrite an existing key. |
| ShellCheck fails | Fix the reported issue, run `bash -n`, then rerun `make lint-shell`. Do not globally disable lint rules. |
| LF/CRLF differences appear | Check `.gitattributes` and `.editorconfig`. Shell scripts require LF. LICENSE has a deliberate CRLF checkout exception; do not normalize it. |
| Global Git ignore file is inaccessible | Repository checks still use `.gitignore`. Request the necessary execution permission for Git operations; do not change global Git settings to suppress the warning. |
| Push is rejected | Preserve local work and inspect remote divergence/authentication privately. Never force push, overwrite remote commits, or publish credentials. |

## Safe inspection commands

In Ubuntu, these checks do not contact Azure:

```bash
make doctor
make lint-shell
make test-local
systemctl is-active docker
docker compose version
pipx list
ssh-keygen -lf ~/.ssh/azurecloudops_ed25519.pub -E sha256
```

Only run the fingerprint command when the public key exists. Do not display private key files, environment dumps, Azure account output, Docker credentials, or raw credential-manager logs.

## Recovery and repeat execution

Setup installs missing dependencies and reuses existing commands. It does not perform a broad system upgrade, remove unrelated software, alter execution policy, restart Windows/WSL, migrate the repository, or authenticate to Azure. A dependency installation may require compatible OS package updates; inspect package-manager output.

Do not edit a setup script while it is running. Finish or stop the intended operation safely before changing and rerunning it. Package-manager operations must remain sequential; independent per-user and editor installations can run separately.

Smoke-test cleanup targets only containers carrying that run's label and unique names. It does not prune images, volumes, or unrelated containers. Images remain cached for repeat tests. If interrupted, inspect the test label before approving removal of any leftover container.

Record actual exit codes and retest failed checks after resolving the cause. A passing smoke test does not prove Azure connectivity, client isolation, backup recovery, or production readiness.
