# Security policy

## Project status and supported scope

This repository is a pre-deployment educational project. The current line includes a local synthetic Compose lab, validation scripts, Terraform modules and guarded guest roles; Azure has not been deployed. Review elevated installation actions and package-source trust before execution. There are no supported production releases, deployed services, or validated security guarantees. Security review currently applies to the main development line and its documented design.

## Reporting a vulnerability

Do not publish exploit details, credentials, actual subscription identifiers, or client information in a public issue. Use the repository's **Security > Report a vulnerability** option if the maintainer has enabled private vulnerability reporting. This setting has not been verified in Phase 01. If the option is unavailable, open a minimal issue asking the maintainer to establish a private reporting channel, without including sensitive details. No private email address or response-time commitment is asserted here.

A private report should identify the affected revision and component, impact, prerequisites, safe reproduction steps using synthetic data, and any proposed fix. Do not test against third-party systems or cloud resources without their owner's authorization.

## Accidental secret exposure

1. Stop sharing the affected output and notify the owner through a private channel.
2. Revoke or rotate exposed credentials promptly; deleting a file is insufficient.
3. Review audit records and affected access scopes. Treat state, plans, inventories, backups, and CI artifacts as potential disclosure sources.
4. Coordinate removal from files, artifacts, and history with the repository owner. Rewriting shared history requires separate approval.
5. Add prevention appropriate to the cause and document only a sanitized incident summary.

Ignore rules are a convenience, not a security boundary. Local heuristic/Gitleaks checks are implemented and executed as recorded in evidence. Protected deployment environments, branch rules, OIDC and actual account access reviews remain unverified. See [security design](docs/security-design.md) for the proposed threat model and validation requirements.
