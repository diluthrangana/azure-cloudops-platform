# VM lifecycle and maintenance

Use scoped read-only inventory/status wrappers with a private scope file. Confirm project/owner/environment tags and guest/application health. Start/restart/deallocate/resize/recreate wrappers remain blocked pending a reviewed mutation release. Before a restart, drain traffic and verify a healthy second backend; before recreation, verify separate persistent storage and a tested restore. Stopped is not deallocated; disks/IPs and retained services can continue charging.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
