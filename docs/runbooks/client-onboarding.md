# Client onboarding

Use synthetic aliases only. Run `python3 scripts/onboard-client.py infrastructure/clients/clients.example.json`. The utility validates exact fields, canonical CIDRs, hub/VPN/client overlaps, tier nesting, app counts and exposure type. It writes disabled Terraform parameters and a handover report under ignored `.local/onboarding/`; it does not provision anything.

Client A models retail public ingress; Client B models private finance access. The workflow is requirements → address/security review → profile/SKU/storage decision → cost coverage → configuration/plan → separate cloud approval → provisioning → guest configuration → app/DB → allowed/denied traffic → monitoring → tested restore → handover. Code generation and unit validation are the completed local part; unperformed cloud steps must remain BLOCKED.

A third client can be added to the Terraform map without copying modules. The fixed two-client local Compose topology does not yet generate a third client automatically. Record this limit instead of claiming a complete dynamic onboarding runtime.
