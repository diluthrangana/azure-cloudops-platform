# Security architecture

See the [threat model](../security/threat-model.md), [implemented controls and gaps](../security/security-controls.md), and [gateway design](gateway-design.md). The original [security design](../security-design.md) remains a record of proposed control-plane and guest requirements. Actual evidence is linked from [implementation status](../implementation-status.md).

Private workload networks and least-privilege database roles are local controls. Azure RBAC, Entra MFA policy, OIDC trust, live NSG evaluation and WireGuard peer revocation are not locally proven. All workload, identity, billing and evidence boundaries must be revalidated in an approved Azure environment.
