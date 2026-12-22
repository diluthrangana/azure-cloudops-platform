# Infrastructure checks

`make terraform-validate` checks formatting, initializes without a backend using committed provider locks, validates both roots and runs mock-provider tests. Core tests cover disabled default, approval refusal, overlapping CIDRs and enabled private NIC/NSG wiring; native tests cover disabled resources and unreviewed enablement. No Azure authentication occurs. Local policy and module scanner findings are separate from successful validation.
