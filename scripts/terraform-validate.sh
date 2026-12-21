#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
export CHECKPOINT_DISABLE=1
terraform -chdir="$root/infrastructure" fmt -check -recursive
for environment in azure-core azure-native; do
  terraform -chdir="$root/infrastructure/environments/$environment" init -backend=false -input=false -lockfile=readonly
  terraform -chdir="$root/infrastructure/environments/$environment" validate -no-color
  terraform -chdir="$root/infrastructure/environments/$environment" test -no-color
done
