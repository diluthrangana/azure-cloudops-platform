# SSH and ProxyJump

Generate the dedicated encrypted Ed25519 key only in a private interactive Linux terminal. Verify the gateway host key using a trusted provisioning channel and keep StrictHostKeyChecking enabled. Reach the gateway through an authorized WireGuard tunnel; use ProxyJump for private clients and restrict PermitOpen to approved destinations. Do not copy a private key or forward an agent onto the gateway. Revoke SSH authorized keys independently from Entra identities. SSH runtime tests remain blocked until a project guest exists.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
