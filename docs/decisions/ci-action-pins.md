# CI source review

Verified 2026-12-21 against the official GitHub tag API:

- `actions/checkout` v6: `d23441a48e516b6c34aea4fa41551a30e30af803`.
- `hashicorp/setup-terraform` v3: `b9cd54a3c349d3f38e8881555d616ced269862dd`; requested CLI 1.17.3.

Every workflow is manual dispatch only and requires the repository's `ACOPS_CI_FREE_USAGE_VERIFIED` variable before allocating a hosted runner. This variable records a human allowance review; it is not a billing cap. No workflow was dispatched as part of implementation. Cloud workflows intentionally fail without requesting OIDC credentials or executing Azure commands. Protected environments, actual federation, account offer and live cloud approval remain blocked prerequisites.

References: [checkout source](https://github.com/actions/checkout/tree/d23441a48e516b6c34aea4fa41551a30e30af803), [Terraform setup source](https://github.com/hashicorp/setup-terraform/tree/b9cd54a3c349d3f38e8881555d616ced269862dd). Pinned source is a review checkpoint, not a guarantee that dependencies remain vulnerability-free.

CI Ansible pins match the executed local versions: [ansible-core 2.21.7](https://pypi.org/project/ansible-core/2.21.7/) and [ansible-lint 26.11.1](https://pypi.org/project/ansible-lint/26.11.1/), checked against official PyPI metadata on 2026-12-21. The integration workflow installs Ansible's Python environment because backup encryption reuses its established cryptography dependency. Workflow YAML and dependencies were reviewed locally; this does not claim a successful hosted run.
