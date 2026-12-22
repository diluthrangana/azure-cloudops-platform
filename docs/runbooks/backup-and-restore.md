# Backup and restore

Run make local-backup and bash scripts/verify-backup.sh. pg_dump output is compressed and Fernet-encrypted into timestamped archives with SHA-256 ciphertext manifests under the private runtime; retention keeps seven per client. Run make local-restore-test to create an isolated random database, restore schema/data, compare records, measure elapsed time and remove only that database. It then recreates an app and verifies persistence. Production overwrites are intentionally not implemented. Restore time is the observed local procedure duration, not an Azure RTO guarantee. Scheduled RPO, off-host recovery and independent key recovery remain unmeasured. The local backup key is preserved at mode 0600 and must be retained; never print it or store it beside an exported archive.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
