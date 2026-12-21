# Persistent engineering guidance

## Scope and truthful status

AzureCloudOps is an individual Azure infrastructure and MSP operations portfolio. Prioritize Linux, networking, identity, infrastructure automation, observability, and recovery. Application code must remain a minimal workload for exercising these systems.

The master implementation specification is AzureCloudOps_Codex_Master_Prompt.pdf. The user authorized all feasible local phases and verified commits/pushes on 2026-12-21; the former Phase 02-only restriction is superseded. Read docs/implementation-status.md before resuming, and docs/development-setup.md for environment results and blockers. Cloud execution still needs separate explicit scope and billing approval. Mark features **planned**, **implemented**, or **tested** accurately. A tested claim requires actual execution, environment, date, expected and observed results, and sanitized evidence. Never fabricate output, screenshots, benchmarks, or deployment history.

## Working conventions

- Inspect the worktree, relevant documentation, and nested guidance before editing. Preserve unrelated user changes and the existing MIT license byte for byte.
- Work only within the requested phase. Commit or push only when the user explicitly authorizes it; stage only task-owned paths and preserve other worktree changes. Never force push. Cloud provisioning and destructive actions still require explicit scope approval.
- Keep professional English documentation and relative Markdown links. Use Mermaid for architecture diagrams and identify proposed topology explicitly.
- Follow `.editorconfig`; prefer UTF-8, LF, a final newline, and two-space YAML/HCL indentation. Use four spaces for Python when needed.
- Keep changes small and reviewable. Document rationale, verification, limitations, and any changed assumptions. Update README status, roadmap, and changelog when capabilities change.
- Use descriptive lowercase resource aliases and kebab-case filenames. Proposed Azure naming: `acops-<environment>-<client-or-shared>-<role>` with service-specific limits checked during implementation. Use synthetic client aliases only.
- Do not install tools or dependencies merely to make a documentation change. Pin reviewed tool/provider versions when implementation starts; commit Terraform dependency lock files.

## Architecture decisions to retain

- Separate reusable Terraform modules from environment composition. Terraform owns Azure resources; Ansible owns guest configuration; Compose owns the minimal container workload. Avoid competing ownership of the same setting.
- Use a shared hub and one spoke per client, each with separate application and database subnets. Resource groups define lifecycle and RBAC scopes, not network security boundaries.
- Use private workload NICs and explicit NSG rules. No public database or client workload management endpoints; no open internet SSH. Peering must not permit unauthorized cross-client access.
- Plan WireGuard administration, an SSH jump host, Linux NAT, and Nginx reverse proxy/load balancing as distinct logical roles. Consolidation in a credit-backed lab needs a documented isolation tradeoff; it is not high availability.
- VNet peering is non-transitive. Design UDRs, forwarding, firewall rules, and symmetric return routes explicitly, especially for VPN clients. Verify effective routes and both allowed and denied traffic.
- Nginx is a self-managed reverse proxy, not native Azure Application Gateway. Linux NAT is not the managed Azure NAT Gateway service. Native alternatives remain opt-in and cost-reviewed.
- Azure Monitor/Network Watcher and Prometheus/Grafana complement one another; do not enable paid telemetry features by implication.
- Use Microsoft Entra ID and least-privilege Azure RBAC for control-plane access. Linux SSH and WireGuard identities require separate lifecycle management unless an explicit integration is implemented.

## Cost and approval safeguards

1. Target personal expenditure is zero. Default to local-only work if eligibility, credit balance, expiry, coverage, or billing safeguards are unknown.
2. Never assume a resource or service is free. Verify the actual account offer, SKU, region, quantity, storage, traffic, and dependent resources before proposing provisioning. Include state storage, logs, backups, public IPs, disks, and peering in estimates.
3. Do not execute `terraform apply`, resource-creation commands, backend bootstrapping, or a cloud deployment workflow without explicit manual approval of that operation and its reviewed scope. General project intent is not deployment approval. Reapprove changed plans or expired cost assumptions.
4. Keep expensive native services and paid trials disabled by default. Do not upgrade an account, remove a spending limit, purchase a reservation, or enable a paid service automatically.
5. Budget alerts are not spending caps. Do not claim that alerts, shutdown scripts, or `.env` flags guarantee zero spend. Stopping a VM does not eliminate all associated charges.
6. Future deployment workflows require manual dispatch, a protected approval step where supported, minimal permissions, and an approved plan tied to the reviewed revision. If enforceable approval controls are unavailable, keep cloud execution disabled and use an explicitly approved manual procedure.
7. Resource deletion, restore overwrites, and destruction require explicit scope approval. Maintain a cleanup inventory; do not delete unrelated resources.

## Security requirements

- Never commit actual credentials, tokens, passwords, private keys, subscription identifiers, tenant/client identity values, client data, raw plans, or raw state. Review sanitized examples even when ignore rules allow them.
- Keep private inventories, vault passwords, environment files, generated output, and raw evidence outside tracked files. `.gitignore` does not remove tracked secrets or detect secrets in arbitrary filenames.
- Use SSH keys, verified host keys, no root/password SSH, and restricted administration sources. Do not disable host-key checks or use insecure TLS flags to make tests pass.
- Use OIDC federation for future GitHub Actions Azure access; no long-lived client secrets. Limit federation subjects to the intended repository/environment. Do not grant deployment tokens to untrusted pull requests.
- Apply least privilege per client and environment. Avoid subscription-wide Owner credentials for routine work; separately approve any identity/RBAC bootstrap.
- Future Terraform state must use an approved encrypted, access-controlled backend with locking and recovery. Treat plans, outputs, and state as sensitive even when values are marked `sensitive`.
- Pin external actions to reviewed commit SHAs and images to reviewed versions/digests. Do not expose Docker sockets or use privileged containers without a documented requirement.
- Use synthetic data. Redact identifiers, addresses tied to people, tokens, client information, and secrets from logs and screenshots before publication.

## Testing standards

- Phase 01 checks: required paths, preserved license, local Markdown links, whitespace, safe example tracking, representative secret exclusions, and absence of deployment artifacts. Do not call these Azure integration tests.
- Later static checks: Terraform formatting/validation, linting and security review; Ansible syntax/lint; Compose validation; secret scanning. Check modes and plans can still contact services: explain scope and use local checks where possible.
- `tests/connectivity/`: exercise approved ingress, administration, application-to-database, DNS, egress, and return routes. Record source, destination, port, expected result, and timeout.
- `tests/security/`: verify denied cross-client, public database, internet SSH, and unauthorized control-plane access as well as allowed paths. Run only against authorized lab targets.
- `tests/recovery/`: restore synthetic data to an isolated target, validate integrity and permissions, measure actual recovery time and data loss, and verify cleanup.
- Record commands and real outcomes. Never mark a skipped or unavailable check as passed. A successful static check does not prove isolation, availability, restoration, or zero cost.
- Avoid tests that merely restate implementation. Run checks appropriate to the change and report limitations plainly.

## Phase 02 development environment

- Prefer the existing Ubuntu WSL2 distribution on Windows. Keep this checkout in place unless a migration is separately reviewed; inspect uncommitted changes first.
- Use `make setup`, `make doctor`, `make lint-shell`, and `make test-local` from Ubuntu. Scripts must not authenticate to Azure or create, change, or destroy cloud resources.
- Reuse working installations. Install missing tools only from reviewed official sources, verify repository signing keys, and preserve unrelated packages and configuration. Never use insecure TLS or disable signature checking.
- Setup supports Ubuntu 22.04/24.04. Windows setup detects existing WSL2 and Docker Desktop before selecting a local engine. Do not install a second Docker engine alongside Desktop integration.
- Elevated package installation and writes outside the workspace require the execution interface's approval. Do not bypass sudo, UAC, execution policy, or sandbox controls.
- Per-user Ansible tools belong in pipx environments under Linux home, not the Windows-mounted repository. Prefer PATH-based editor tool discovery and repository-relative configuration paths.
- The dedicated key is `~/.ssh/azurecloudops_ed25519` in Linux home. Never overwrite a key or put its passphrase in chat, command arguments, environment variables, or logs. Generate it only through a private interactive terminal with a non-empty passphrase.
- Doctor must return non-zero for missing mandatory tools, inaccessible local Docker, or a missing/unsafe SSH key. Warnings must not be mislabeled as passes.
- Smoke tests must refuse remote Docker endpoints, use a reviewed image digest, avoid published ports and privileged mounts, remove only their own disposable containers, and never prune unrelated Docker data.
- `.gitattributes` enforces LF for scripts/configuration; keep LICENSE exempt. Only reviewed shared settings/extensions are allowed under `.vscode/`; local machine overrides remain ignored.
- Report exact validation outcomes and remaining blockers. A partly completed environment is not Phase 03 readiness or Azure deployment evidence.
