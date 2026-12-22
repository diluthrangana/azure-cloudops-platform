# Contributing

Read [AGENTS.md](AGENTS.md), the master PDF and [implementation status](docs/implementation-status.md) before editing. Preserve unrelated work and the MIT license bytes. Keep infrastructure/operations primary and the synthetic application minimal.

Run relevant Make targets and record environment/date, expected/observed outcomes, failures and cleanup. Review relative Markdown links, UTF-8/LF, ignored secret/state boundaries, dependency pins and the staged diff. Do not label unexecuted or skipped checks as passed. Keep raw evidence, identities, state/plans and credentials private.

Terraform owns Azure resources; Ansible owns guest configuration; Compose owns local workload lifecycle. New clients should use validated configuration maps, not copied modules. Keep native/billable options off and document isolation/availability tradeoffs.

Commit/push only with explicit user authorization; the master implementation task grants that authorization for reviewed project milestones. Stage task-owned paths, use descriptive conventional messages and never force push. Cloud provisioning/deletion needs separate operation-specific approval and verified cost protection. A workflow dispatch, commit, variable or plan does not supply that approval.

Hosted CI remains manual and allowance-gated until actual free usage is verified. Never grant deployment credentials to untrusted code. Report vulnerabilities through [SECURITY.md](SECURITY.md), not public logs containing sensitive values.
