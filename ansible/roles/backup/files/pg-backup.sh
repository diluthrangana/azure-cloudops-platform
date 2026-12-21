#!/usr/bin/env bash
set -euo pipefail
umask 077
directory=/var/backups/azurecloudops
stamp=$(date -u +%Y%m%dT%H%M%SZ)
file="$directory/workload-$stamp.dump"
[[ ! -e $file ]] || exit 1
trap 'rm -f -- "$file.partial"' EXIT
pg_dump -d workload -Fc --no-owner --no-acl >"$file.partial"
pg_restore --list "$file.partial" >/dev/null
mv -- "$file.partial" "$file"
sha256sum "$file" >"$file.sha256"
