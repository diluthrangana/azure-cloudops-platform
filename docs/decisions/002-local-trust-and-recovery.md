# ADR 002: local trust, secrets and recovery

Accepted 2026-12-21. Use separate public/private Nginx processes, per-client database networks, non-root workloads and no host-published DB ports. Trust the local certificate explicitly in tests; do not install trust roots globally or disable TLS validation.

Store generated credentials/TLS/backup material under Linux home with private parent directories. Bind-mounted secret files need read access for the intended container UID; restricted parent traversal protects host access. This is suitable only for synthetic local workloads, not a production secrets manager.

Recovery creates a random disposable database and verifies all records without overwriting the source. Keep seven per-client backups. Local backups now use authenticated encryption as recorded in ADR 004. Independent off-host copies and key-recovery testing remain prerequisites for real data.
