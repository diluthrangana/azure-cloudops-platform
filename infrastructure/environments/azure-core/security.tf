locals {
  deny_in  = { priority = 4000, direction = "Inbound", access = "Deny", protocol = "*", source = "*", destination = "*", port = "*" }
  deny_out = { priority = 4000, direction = "Outbound", access = "Deny", protocol = "*", source = "*", destination = "*", port = "*" }
  # Only Azure platform DNS and explicit HTTPS maintenance egress; no arbitrary east-west traffic.
  platform_rules = {
    dns           = { priority = 200, direction = "Outbound", access = "Allow", protocol = "*", source = "*", destination = "AzurePlatformDNS", port = "53" }
    block_clients = { priority = 300, direction = "Outbound", access = "Deny", protocol = "*", source = "*", destination = "10.0.0.0/8", port = "*" }
    https         = { priority = 400, direction = "Outbound", access = "Allow", protocol = "Tcp", source = "*", destination = "Internet", port = "443" }
    deny_in       = local.deny_in
    deny_out      = local.deny_out
  }
}
module "tier_nsgs" {
  for_each            = local.tiers
  source              = "../../modules/network-security-group"
  name                = "${local.prefix}-${each.key}-nsg"
  resource_group_name = module.client_groups[each.value.client].name
  location            = var.location
  subnet_id           = module.tiers[each.key].id
  tags                = merge(local.tags, { client = each.value.client })
  rules = merge(local.platform_rules, {
    ssh = { priority = 100, direction = "Inbound", access = "Allow", protocol = "Tcp", source = "10.0.1.4/32", destination = each.value.cidr, port = "22" }
    service = { priority = 110, direction = "Inbound", access = "Allow", protocol = "Tcp",
      source = each.value.role == "app" ? "10.0.1.4/32" : var.clients[each.value.client].app_cidr,
    destination = each.value.cidr, port = each.value.role == "app" ? "8000" : "5432" }
    }, each.value.role == "app" ? {
    own_db = { priority = 100, direction = "Outbound", access = "Allow", protocol = "Tcp", source = each.value.cidr,
    destination = var.clients[each.value.client].db_cidr, port = "5432" }
  } : {})
}
module "hub_nsg" {
  count               = var.enabled ? 1 : 0
  source              = "../../modules/network-security-group"
  name                = "${local.prefix}-shared-edge-nsg"
  resource_group_name = module.hub_group[0].name
  location            = var.location
  subnet_id           = module.hub_subnets["edge"].id
  tags                = merge(local.tags, { client = "shared" })
  rules = merge(local.platform_rules, {
    public_https = { priority = 100, direction = "Inbound", access = "Allow", protocol = "Tcp", source = "Internet", destination = "10.0.1.4", port = "443" }
    vpn          = { priority = 110, direction = "Inbound", access = "Allow", protocol = "Udp", source = var.admin_source_cidr, destination = "10.0.1.4", port = "51820" }
    # Forwarded maintenance traffic arrives at the appliance NIC with its original destination.
    nat_https = { priority = 120, direction = "Inbound", access = "Allow", protocol = "Tcp", source = "10.0.0.0/8", destination = "Internet", port = "443" }
    }, merge({}, [for alias, client in local.clients : {
      "${alias}-app" = { priority = 100 + index(sort(keys(local.clients)), alias) * 10, direction = "Outbound", access = "Allow", protocol = "Tcp", source = "10.0.1.4", destination = client.app_cidr, port = "8000" }
      "${alias}-ssh" = { priority = 101 + index(sort(keys(local.clients)), alias) * 10, direction = "Outbound", access = "Allow", protocol = "Tcp", source = "10.0.1.4", destination = client.vnet_cidr, port = "22" }
  }]...))
}
module "management_nsg" {
  count               = var.enabled ? 1 : 0
  source              = "../../modules/network-security-group"
  name                = "${local.prefix}-shared-management-nsg"
  resource_group_name = module.hub_group[0].name
  location            = var.location
  subnet_id           = module.hub_subnets["management"].id
  tags                = merge(local.tags, { client = "shared" })
  rules               = { deny_in = local.deny_in, deny_out = local.deny_out }
}
