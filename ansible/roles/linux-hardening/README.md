# linux-hardening

Guest configuration for explicitly authorized disposable Ubuntu 24.04 project hosts. Not applied to the operator workstation. Read [status](../../../docs/implementation-status.md) for syntax/lint/runtime evidence. Variables beginning with `acops_` belong in an ignored inventory; credentials must not enter Git. Package versions must be supplied in `acops_package_versions` from a reviewed signed Ubuntu repository inventory; missing pins prevent installation. Guest runtime/idempotency remains untested.
