# key-vault

RBAC vault with purge protection and no public data plane. Private endpoint/DNS and separately approved role assignments are prerequisites for use; no keys/secrets enter Terraform.

AzureRM 4.63.0. This module defines real resources but has not been deployed. See the [implementation status](../../../docs/implementation-status.md) for executed validation. Composition owns approval and cost gates. Never apply this module independently without approved scope.
