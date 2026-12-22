#!/usr/bin/env python3
"""Exercise a real owned backup verification failure and alert recovery."""
import lab


def main():
    lab.guard()
    target = lab.backup("a")
    original = target.read_bytes()
    other_client = (lab.RUNTIME / "telemetry/backup-b.json").read_bytes()
    try:
        lab.private_write(target, original + b"intentional-synthetic-corruption")
        try:
            lab.verify_backup(target)
        except RuntimeError:
            pass
        else:
            raise AssertionError("Invalid archive was accepted")
        lab.wait_alert("BackupOperationFailed")
        assert (lab.RUNTIME / "telemetry/backup-b.json").read_bytes() == other_client
        print("PASS actual checksum verification failure fires BackupOperationFailed; Client B status unchanged", flush=True)
    finally:
        lab.private_write(target, original)
        lab.verify_backup(target)
    lab.wait_alert("BackupOperationFailed", False)
    print("PASS verified archive restored and real backup alert cleared")


if __name__ == "__main__":
    main()
