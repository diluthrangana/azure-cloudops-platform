# Controls and validation boundaries

Implemented local controls: non-root application and database processes; read-only roots and bounded tmpfs; dropped capabilities/no-new-privileges; resource limits; loopback-only public/monitoring ports; no published DB/client-B ports; separate per-client secrets; strict TLS verification in automated tests; synthetic-only record API; public mutation denial; schema privilege rejection; explicit negative connectivity tests; checksummed encrypted private local backups.

Terraform controls: no resources by default; explicit core/native profile review; no provider auto-registration; private workload NICs; key-only SSH; explicit NSG deny rules before Azure defaults; restricted administrative source; no public database; explicit UDR/NIC forwarding; optional paid services isolated/off. Native integrations need actual prerequisite review and are not operational simply because validation passes.

Guest roles: require authorized inventory, Ubuntu 24.04, existing administrator keys and explicit network-change authorization. SSH host checking remains on. No guest role has been applied to the operator host. Role syntax/lint does not prove idempotency or safe lockout recovery.

Gaps: actual Entra/RBAC/OIDC; protected CI deployment environments; off-host backups and independent key recovery; VPN/NAT runtime; guest role idempotency; signed end-to-end dependency attestation; Azure policy assignments; actual control-plane deny tests. See [implementation status](../implementation-status.md) for scan findings and executed evidence. Never hide skipped or failed checks to make a completion claim.
