# Approved VM provisioning

No VM creation is authorized. Complete the core deployment gate, verify SKU/image, review private NIC/NSG/routes/disk inventory and approve the exact plan. After provisioning, record resource ownership privately, verify host keys from a trusted channel and test key-only access. Never treat terraform validate as provisioning evidence.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
