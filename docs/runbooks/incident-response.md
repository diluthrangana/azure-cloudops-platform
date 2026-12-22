# Incident response

Confirm scope with sanitized observations and preserve raw evidence privately. For local incidents, stop only owned affected containers, preserve volumes and restore a clean configuration; do not prune shared Docker state. Revoke exposed credentials through their actual authority, then validate isolation and recovery. Azure containment/deletion and identity changes require explicit scope approval. Record impact, timeline, root cause, actions and remaining uncertainty without inventing data-loss or outage metrics.

See [implementation status](../implementation-status.md) for actual tests and [zero-cost policy](../cost-management/zero-cost-policy.md) for approval boundaries.
