# Disaster recovery

Use the [backup/restore runbook](backup-and-restore.md) for the executable local procedure. Target objective for the synthetic local exercise is restoration within five minutes and zero loss of the records present at the backup snapshot; actual measured time must be taken from evidence. A periodic production RPO has not been established.

The test validates checksum, authenticated decryption, schema and all records in a random disposable database, removes only that restore target, recreates a project app and verifies persistence. It never overwrites the source database. Preserve real failure output privately and record the sanitized command/outcome/date/environment. Local backup encryption and restoration have been exercised. Backups and their key on the same host do not survive host loss; independent key recovery, off-host copies and Azure disk/VM recovery remain unimplemented or untested prerequisites.

Any real restore overwrite, cloud disk/snapshot operation or deletion requires explicit scope approval and verified cost coverage. No Azure recovery claim is made.
