# application-gateway

Native Standard_v2 HTTPS single-client listener, readiness probe and Key Vault certificate reference. Dedicated /24 recommended. Identity permissions/private Key Vault reachability and frontend/backend NSGs are approved prerequisites. It is not HA at capacity one and does not implement the local proxy mutation-path filter; keep the app private until equivalent application authorization is reviewed.

AzureRM 4.63.0. This module defines real resources but has not been deployed. See the [implementation status](../../../docs/implementation-status.md) for executed validation. Composition owns approval and cost gates. Never apply this module independently without approved scope.
