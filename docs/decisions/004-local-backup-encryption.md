# ADR 004: encrypted local synthetic backups

Accepted 2026-12-21. The local controller compresses pg_dump output, then uses the established `cryptography.fernet.Fernet` API for authenticated encryption before writing it. It reuses the mandatory Ansible Python environment's cryptography library; it does not implement a custom cipher or expose keys in arguments, environment variables or logs. A synthetic encrypt/decrypt roundtrip was executed successfully on this environment; full database restoration still needs its own runtime evidence.

The generated key stays at mode 0600 under the private Linux-home runtime and is never mounted into an application/database container. Existing keys are preserved. Backups are mode 0600, have SHA-256 ciphertext manifests and require both checksum validation and successful authenticated decryption before pg_restore receives plaintext through a pipe. No plaintext archive is written by the local controller.

This protects a separately copied archive from disclosure without its key; it does not protect against compromise or loss of the host that holds both. Off-host key custody, key recovery and rotation exercises remain outstanding. Losing the key loses access to all retained archives. The in-memory API is suitable for the small synthetic dataset only; production-sized backup streaming requires a separately reviewed tool. The guest Ansible backup role remains a compressed local procedure and does not yet implement this encryption integration.

Reference reviewed 2026-12-21: [cryptography Fernet documentation](https://cryptography.io/en/latest/fernet/).
