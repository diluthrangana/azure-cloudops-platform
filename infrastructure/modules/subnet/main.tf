resource "azurerm_subnet" "this" {
  name                            = var.name
  resource_group_name             = var.resource_group_name
  virtual_network_name            = var.virtual_network_name
  address_prefixes                = [var.cidr]
  default_outbound_access_enabled = false
}
