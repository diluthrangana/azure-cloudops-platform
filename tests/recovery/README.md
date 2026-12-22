# Recovery checks

`make local-restore-test` invokes the [local controller](../../scripts/lab.py): compressed dump/checksum, disposable database restore, full record comparison, restored access check, actual elapsed measurement, owned target cleanup and app recreation. No source restore overwrite is implemented. Evidence must be taken from actual execution, never from this procedure alone.
