# Security design

**Status:** Azure controls below are proposed acceptance criteria. Local container controls and static infrastructure checks have been implemented; consult [security controls](security/security-controls.md), [scan findings](security/scan-findings.md) and [dated evidence](evidence/README.md) for their exact verification scope. No Azure security assessment or deployment is claimed.

## Trust boundaries and threat model

Protect client separation, administrator access, control-plane authority, configuration/state, synthetic workload data, backup material, and billing exposure. Relevant threats include an exposed SSH service, compromised application, lateral movement between clients, a malicious pull request, leaked infrastructure state, stolen VPN keys, and unauthorized resource creation.

| Boundary / threat | Planned control | Required verification |
| --- | --- | --- |
| Internet to management | WireGuard with individual peers; private jump host; no public SSH | Allowed VPN path works; unauthorized peers and internet SSH fail |
| Internet to applications | Nginx TLS ingress; private backends; minimal exposed ports | TLS/host routing checks and direct-backend denial |
| Application to database | Same-client source and selected port only; separate credentials | Authorized app succeeds; other clients and hub proxy fail |
| Client to client | Separate spokes, explicit NSG denies, appliance forwarding restrictions | Denied traffic in both directions, including through NAT |
| Human to Azure | Entra identities, MFA where available, least-privilege group-based RBAC | Approved operations succeed; out-of-scope operations fail |
| CI to Azure | OIDC federation, narrow subject and RBAC, manual authorization | Unapproved revision/environment cannot obtain deployment authority |
| Repository to secrets | Ignored local files, safe templates, future scanning and review | Representative exclusions and content scanning |
| Host to data/state/backup | Restricted permissions, encryption, separate access, retention | Unauthorized read denied; authorized restore verified |

Resource groups are RBAC/lifecycle scopes, not complete tenant security boundaries. A shared hub creates common failure and compromise risk. A real MSP with strict regulatory or customer requirements may need separate subscriptions/tenants and stronger dedicated controls; that is outside this lab's current claim.

## Human and automation identities

Use separate human and automation identities. Prefer scoped roles at client/shared resource-group level, with just enough authority for the approved operation. Subscription-wide Owner access is not a routine deployment requirement. Identity creation and role assignment need separately approved bootstrap permissions; do not let a deployment identity grant itself more access.

Plan OIDC federation from the intended GitHub repository and protected environment to Microsoft Entra ID, with no stored Azure client secret. Restrict trust subjects and workflow permissions; grant `id-token: write` only to the job that needs it. Keep untrusted PR validation free of cloud credentials, avoid executing untrusted code in privileged contexts, and pin third-party actions. See [Microsoft's GitHub OIDC guidance](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect).

Review GitHub plan/repository support for required reviewers and deployment controls before implementation. Manual dispatch alone is not the complete authorization design. Where enforceable approval is unavailable, keep CI provisioning disabled and use a separately approved operator procedure. Do not assume Conditional Access, privileged identity tooling, or other premium features are included in an account.

Entra/RBAC protects Azure control-plane actions. SSH keys and WireGuard peer keys require their own issuance, expiry/review, and revocation procedures; Entra group removal alone does not revoke them without an implemented integration.

## Host and workload controls

- Use supported Linux images, a minimal package set, timely patching, and deliberate reboot windows.
- Use named administrator accounts, key-only SSH, verified host keys, least-privilege sudo, and no direct root login.
- Restrict WireGuard peers and jump-host destinations by operator/client assignment. Do not copy operator private keys onto the jump host or enable SSH agent forwarding by default.
- Use host firewalls alongside NSGs. Review Docker's firewall/port-publishing behavior so it does not bypass intended filtering.
- Keep application/database ports private. Use separate per-client credentials and least-privilege database users.
- Prefer unprivileged containers, restricted mounts, and reviewed images. VPN/NAT may require host networking capabilities; grant only those needed after explicit design review.
- Terminate public TLS at Nginx with approved certificate handling. Document whether upstream TLS is required; never call cleartext upstream traffic end-to-end encrypted.
- Bind dashboards/exporters to private paths, authenticate Grafana, and avoid default passwords. Metrics and logs may disclose infrastructure details.

## Secrets, state, and evidence

Store actual secrets in an approved private mechanism chosen in a later phase; any cloud secret service needs a cost review. Keep identity values blank in examples. Do not commit even encrypted credential inventories by default; encrypted files still create key-lifecycle and disclosure risk.

Terraform state and plans can contain sensitive values despite display masking. Future state needs encryption, restricted identities, locking, recoverable versions, and separate client/environment access boundaries. Limit access and retention of plan artifacts; do not attach them to public CI logs or issues.

Use synthetic client aliases and data throughout the portfolio. Review screenshots, logs, and exported dashboards manually before publication. Strip subscription/tenant/client identity values, tokens, private keys, personal data, internal client details, and unnecessary resource identifiers. Evidence must be real and accurately scoped.

## Monitoring and incident readiness

Plan audit visibility for identity changes, SSH/VPN access, configuration drift, application health, and backup failures. Review telemetry costs and retention before enabling Azure Monitor or Network Watcher. Logs require restricted access and must not record secrets.

For an incident, identify scope, contain through approved access/network changes, preserve private evidence, revoke exposed credentials, recover to a known configuration, and validate isolation before reopening service. Follow [SECURITY.md](../SECURITY.md) for repository disclosures and the [recovery runbook](runbooks/disaster-recovery.md) for restoration. No incident-response automation or alert delivery is configured yet.

## Remaining security decisions

The local lab uses PostgreSQL on private TCP 5432, a generated local TLS certificate and separate least-privilege database credentials. Allowed and denied local paths have executed tests. Real domain ownership, VPN peer custody, independent backup-key recovery, live RBAC, CI approval availability and guest hardening execution remain outstanding. Container isolation is not evidence for Azure NSG or VPN behavior.
