variable "enabled" {
  description = "Create the core topology in an approved plan; default creates no Azure resources. This is not deployment authorization."
  type        = bool
  default     = false
}
variable "profile" {
  description = "Explicit profile; local disables all resources."
  type        = string
  default     = "local"
  validation {
    condition     = contains(["local", "azure-core"], var.profile)
    error_message = "Only local or azure-core profiles are supported here."
  }
}
variable "approval_reference" {
  description = "Private reference to manually reviewed cost, revision and operation approval; not a substitute for that approval."
  type        = string
  default     = ""
}
variable "location" {
  description = "Region verified in the account and current cost worksheet; no assumed free region."
  type        = string
  default     = ""
}
variable "owner" {
  description = "Synthetic accountable owner alias."
  type        = string
  default     = "portfolio-operator"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,24}$", var.owner))
    error_message = "Use a short lowercase owner alias."
  }
}
variable "environment" {
  description = "Short environment alias."
  type        = string
  default     = "lab"
  validation {
    condition     = can(regex("^[a-z][a-z0-9]{1,7}$", var.environment))
    error_message = "Environment must contain 2-8 lowercase alphanumeric characters."
  }
}
variable "vm_size" {
  description = "Exact account/region/SKU reviewed in the private worksheet."
  type        = string
  default     = ""
}
variable "image_version" {
  description = "Exact region-verified Ubuntu 24.04 marketplace image version; latest is forbidden."
  type        = string
  default     = ""
}
variable "ssh_public_key" {
  description = "Dedicated operator Ed25519 public key supplied privately; never a private key."
  type        = string
  default     = ""
  sensitive   = true
}
variable "admin_source_cidr" {
  description = "Narrow public IPv4 source for WireGuard only; no public SSH."
  type        = string
  default     = ""
}
variable "enable_private_dns" {
  description = "Optional per-client private DNS zones, separately cost reviewed."
  type        = bool
  default     = false
}
variable "clients" {
  description = "Synthetic clients; 10.x.0.0/16 VNets and nested distinct /24 tiers."
  type = map(object({
    vnet_cidr = string
    app_cidr  = string
    db_cidr   = string
    app_count = number
    public    = bool
  }))
  default = {
    client-a = { vnet_cidr = "10.1.0.0/16", app_cidr = "10.1.1.0/24", db_cidr = "10.1.2.0/24", app_count = 2, public = true }
    client-b = { vnet_cidr = "10.2.0.0/16", app_cidr = "10.2.1.0/24", db_cidr = "10.2.2.0/24", app_count = 1, public = false }
  }
  validation {
    condition = length(var.clients) >= 1 && length(var.clients) <= 3 && alltrue([
      for alias, client in var.clients :
      can(regex("^client-[a-z]$", alias)) && contains([1, 2], client.app_count) &&
      can(regex("^10\\.[1-9][0-9]{0,2}\\.0\\.0/16$", client.vnet_cidr)) &&
      can(cidrnetmask(client.vnet_cidr)) && can(cidrnetmask(client.app_cidr)) && can(cidrnetmask(client.db_cidr)) &&
      endswith(client.app_cidr, ".0/24") && endswith(client.db_cidr, ".0/24") &&
      client.app_cidr != client.db_cidr &&
      join(".", slice(split(".", client.app_cidr), 0, 2)) == join(".", slice(split(".", client.vnet_cidr), 0, 2)) &&
      join(".", slice(split(".", client.db_cidr), 0, 2)) == join(".", slice(split(".", client.vnet_cidr), 0, 2))
    ]) && length(distinct([for client in var.clients : client.vnet_cidr])) == length(var.clients)
    error_message = "Use 1-3 named clients, 1-2 app VMs, distinct canonical 10.x.0.0/16 VNets outside 10.0, and distinct nested /24 tiers."
  }
}
