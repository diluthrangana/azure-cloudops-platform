locals {
  prefix  = "acops-${var.environment}"
  tags    = { project = "azurecloudops", environment = var.environment, owner = var.owner, managed_by = "terraform" }
  clients = var.enabled ? var.clients : {}
  tiers = merge({}, [for alias, client in local.clients : {
    "${alias}-app" = { client = alias, role = "app", cidr = client.app_cidr }
    "${alias}-db"  = { client = alias, role = "db", cidr = client.db_cidr }
  }]...)
  hosts = merge({}, [for alias, client in local.clients : merge({
    "${alias}-db" = { client = alias, tier = "${alias}-db", role = "db", ip = cidrhost(client.db_cidr, 4) }
    }, { for index in range(client.app_count) : "${alias}-app-${index + 1}" => {
      client = alias, tier = "${alias}-app", role = "app", ip = cidrhost(client.app_cidr, index + 4)
    }
  })]...)
}

resource "terraform_data" "approval" {
  input = "No cloud execution is authorized by a configuration flag."
  lifecycle {
    precondition {
      condition = !var.enabled || (
        var.profile == "azure-core" && length(var.approval_reference) > 10 &&
        length(var.location) > 1 && length(var.vm_size) > 1 &&
        can(regex("^[0-9]+\\.[0-9]+\\.[0-9]+$", var.image_version)) &&
        startswith(var.ssh_public_key, "ssh-ed25519 ") &&
        can(cidrnetmask(var.admin_source_cidr)) &&
        try(tonumber(split("/", var.admin_source_cidr)[1]) >= 24, false)
      )
      error_message = "BLOCKED: explicit profile, private approval reference, verified region/SKU/image, Ed25519 key and restricted VPN source are required."
    }
  }
}

module "hub_group" {
  count      = var.enabled ? 1 : 0
  source     = "../../modules/resource-group"
  name       = "${local.prefix}-shared-rg"
  location   = var.location
  tags       = merge(local.tags, { client = "shared" })
  depends_on = [terraform_data.approval]
}
module "client_groups" {
  for_each   = local.clients
  source     = "../../modules/resource-group"
  name       = "${local.prefix}-${each.key}-rg"
  location   = var.location
  tags       = merge(local.tags, { client = each.key })
  depends_on = [terraform_data.approval]
}
module "hub" {
  count               = var.enabled ? 1 : 0
  source              = "../../modules/virtual-network"
  name                = "${local.prefix}-shared-vnet"
  resource_group_name = module.hub_group[0].name
  location            = var.location
  cidr                = "10.0.0.0/16"
  tags                = merge(local.tags, { client = "shared" })
}
module "hub_subnets" {
  for_each             = var.enabled ? { edge = "10.0.1.0/24", management = "10.0.2.0/24" } : {}
  source               = "../../modules/subnet"
  name                 = each.key
  resource_group_name  = module.hub_group[0].name
  virtual_network_name = module.hub[0].name
  cidr                 = each.value
}
module "spokes" {
  for_each            = local.clients
  source              = "../../modules/virtual-network"
  name                = "${local.prefix}-${each.key}-vnet"
  resource_group_name = module.client_groups[each.key].name
  location            = var.location
  cidr                = each.value.vnet_cidr
  tags                = merge(local.tags, { client = each.key })
}
module "tiers" {
  for_each             = local.tiers
  source               = "../../modules/subnet"
  name                 = each.value.role
  resource_group_name  = module.client_groups[each.value.client].name
  virtual_network_name = module.spokes[each.value.client].name
  cidr                 = each.value.cidr
}
module "hub_to_spoke" {
  for_each                  = local.clients
  source                    = "../../modules/vnet-peering"
  name                      = "hub-to-${each.key}"
  resource_group_name       = module.hub_group[0].name
  virtual_network_name      = module.hub[0].name
  remote_virtual_network_id = module.spokes[each.key].id
  allow_forwarded           = false
}
module "spoke_to_hub" {
  for_each                  = local.clients
  source                    = "../../modules/vnet-peering"
  name                      = "${each.key}-to-hub"
  resource_group_name       = module.client_groups[each.key].name
  virtual_network_name      = module.spokes[each.key].name
  remote_virtual_network_id = module.hub[0].id
  allow_forwarded           = true
}
module "routes" {
  for_each            = local.tiers
  source              = "../../modules/route-table"
  name                = "${local.prefix}-${each.key}-routes"
  resource_group_name = module.client_groups[each.value.client].name
  location            = var.location
  subnet_id           = module.tiers[each.key].id
  appliance_ip        = "10.0.1.4"
  tags                = merge(local.tags, { client = each.value.client })
}
module "public_ip" {
  count               = var.enabled ? 1 : 0
  source              = "../../modules/public-ip"
  name                = "${local.prefix}-shared-edge-ip"
  resource_group_name = module.hub_group[0].name
  location            = var.location
  tags                = merge(local.tags, { client = "shared" })
}
module "hub_nic" {
  count               = var.enabled ? 1 : 0
  source              = "../../modules/network-interface"
  name                = "${local.prefix}-shared-gateway-nic"
  resource_group_name = module.hub_group[0].name
  location            = var.location
  subnet_id           = module.hub_subnets["edge"].id
  private_ip          = "10.0.1.4"
  public_ip_id        = module.public_ip[0].id
  ip_forwarding       = true
  tags                = merge(local.tags, { client = "shared" })
}
module "hub_vm" {
  count               = var.enabled ? 1 : 0
  source              = "../../modules/virtual-machine"
  name                = "${local.prefix}-shared-gateway"
  resource_group_name = module.hub_group[0].name
  location            = var.location
  nic_id              = module.hub_nic[0].id
  size                = var.vm_size
  ssh_public_key      = var.ssh_public_key
  image_version       = var.image_version
  tags                = merge(local.tags, { client = "shared" })
}
module "nics" {
  for_each            = local.hosts
  source              = "../../modules/network-interface"
  name                = "${local.prefix}-${each.key}-nic"
  resource_group_name = module.client_groups[each.value.client].name
  location            = var.location
  subnet_id           = module.tiers[each.value.tier].id
  private_ip          = each.value.ip
  tags                = merge(local.tags, { client = each.value.client })
}
module "vms" {
  for_each            = local.hosts
  source              = "../../modules/virtual-machine"
  name                = "${local.prefix}-${each.key}"
  resource_group_name = module.client_groups[each.value.client].name
  location            = var.location
  nic_id              = module.nics[each.key].id
  size                = var.vm_size
  ssh_public_key      = var.ssh_public_key
  image_version       = var.image_version
  tags                = merge(local.tags, { client = each.value.client })
}
module "data_disks" {
  for_each            = { for name, host in local.hosts : name => host if host.role == "db" }
  source              = "../../modules/managed-disk"
  name                = "${local.prefix}-${each.key}-data"
  resource_group_name = module.client_groups[each.value.client].name
  location            = var.location
  virtual_machine_id  = module.vms[each.key].id
  tags                = merge(local.tags, { client = each.value.client })
}
module "dns" {
  for_each            = var.enable_private_dns ? local.clients : {}
  source              = "../../modules/private-dns"
  name                = "${each.key}.acops.internal"
  resource_group_name = module.client_groups[each.key].name
  vnet_ids            = { hub = module.hub[0].id, client = module.spokes[each.key].id }
  records             = { db = cidrhost(each.value.db_cidr, 4), app = cidrhost(each.value.app_cidr, 4) }
  tags                = merge(local.tags, { client = each.key })
}
