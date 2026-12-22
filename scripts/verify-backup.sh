#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
cd "$root"
python3 - <<'PY'
import sys
sys.path.insert(0, 'scripts')
import lab
for client in ('a', 'b'):
    backups = sorted((lab.RUNTIME / 'backups').glob(f'client-{client}-*.backup'))
    if not backups:
        raise SystemExit(f'FAIL no backup for client-{client}')
    lab.verify_backup(backups[-1])
    print(f'PASS latest client-{client} checksum and dump header')
PY
