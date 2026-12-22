# Connectivity checks

Executable checks are consolidated in [local integration tests](../integration/local_test.py) to share lifecycle and timeout handling. They cover gateway/app readiness and app-to-own-DB access. See the [traffic matrix](../../docs/architecture/network-design.md) for source, destination, port, expected behavior and untested Azure paths.
