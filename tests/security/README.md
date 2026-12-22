# Negative-path and repository checks

[Local integration tests](../integration/local_test.py) exercise direct-IP cross-client denial, DB-initiated cross-client denial, gateway-to-DB denial, private-port publishing and public host/path boundaries. [Guard tests](../unit/test_local_guards.py) reject remote Docker and every cloud mutation without calling Azure CLI. Repository and dependency policies are in [security-scan.py](../../scripts/security-scan.py).

These are authorized local tests, not attacks on a third-party system or proof of live Azure RBAC/NSG behavior.
