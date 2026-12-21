resource "terraform_data" "approval" {
  lifecycle {
    precondition {
      condition     = !var.enabled || (length(var.approval_reference) > 10 && length(var.resource_group_name) > 0 && length(var.location) > 0 && length(var.features) == 1)
      error_message = "Native services require separate approval and exactly one reviewed feature per root instance."
    }
    precondition {
      condition     = alltrue([for feature in var.features : contains(["application-security-group", "managed-identity", "key-vault", "storage", "nat-gateway", "load-balancer", "bastion", "vpn-gateway", "application-gateway", "monitoring"], feature)])
      error_message = "Unknown native feature."
    }
  }
}
module "application_security_group" {
  count               = var.enabled && contains(var.features, "application-security-group") ? 1 : 0
  source              = "../../modules/application-security-group"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  depends_on          = [terraform_data.approval]
}
module "managed_identity" {
  count               = var.enabled && contains(var.features, "managed-identity") ? 1 : 0
  source              = "../../modules/managed-identity"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  depends_on          = [terraform_data.approval]
}
module "key_vault" {
  count               = var.enabled && contains(var.features, "key-vault") ? 1 : 0
  source              = "../../modules/key-vault"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  tenant_id           = var.tenant_id
  depends_on          = [terraform_data.approval]
}
module "storage" {
  count               = var.enabled && contains(var.features, "storage") ? 1 : 0
  source              = "../../modules/storage"
  name                = replace(var.name, "-", "")
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  depends_on          = [terraform_data.approval]
}
module "nat_gateway" {
  count               = var.enabled && contains(var.features, "nat-gateway") ? 1 : 0
  source              = "../../modules/nat-gateway"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
  depends_on          = [terraform_data.approval]
}
module "load_balancer" {
  count               = var.enabled && contains(var.features, "load-balancer") ? 1 : 0
  source              = "../../modules/load-balancer"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
  private_ip          = var.private_ip
  backend_nic_ids     = var.backend_nic_ids
  depends_on          = [terraform_data.approval]
}
module "bastion" {
  count               = var.enabled && contains(var.features, "bastion") ? 1 : 0
  source              = "../../modules/bastion"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
  depends_on          = [terraform_data.approval]
}
module "vpn_gateway" {
  count               = var.enabled && contains(var.features, "vpn-gateway") ? 1 : 0
  source              = "../../modules/vpn-gateway"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
  root_certificate    = var.root_certificate
  depends_on          = [terraform_data.approval]
}
module "application_gateway" {
  count                 = var.enabled && contains(var.features, "application-gateway") ? 1 : 0
  source                = "../../modules/application-gateway"
  name                  = var.name
  resource_group_name   = var.resource_group_name
  location              = var.location
  tags                  = var.tags
  subnet_id             = var.subnet_id
  identity_id           = var.identity_id
  certificate_secret_id = var.certificate_secret_id
  hostname              = var.hostname
  backend_ips           = var.backend_ips
  depends_on            = [terraform_data.approval]
}
module "monitoring" {
  count               = var.enabled && contains(var.features, "monitoring") ? 1 : 0
  source              = "../../modules/monitoring"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  vm_id               = var.vm_id
  depends_on          = [terraform_data.approval]
}
