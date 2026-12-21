resource "azurerm_route_table" "this" {
  name                          = var.name
  location                      = var.location
  resource_group_name           = var.resource_group_name
  bgp_route_propagation_enabled = false
  tags                          = var.tags
  route {
    name                   = "explicit-egress"
    address_prefix         = "0.0.0.0/0"
    next_hop_type          = "VirtualAppliance"
    next_hop_in_ip_address = var.appliance_ip
  }
  route {
    name                   = "vpn-return"
    address_prefix         = "172.16.100.0/24"
    next_hop_type          = "VirtualAppliance"
    next_hop_in_ip_address = var.appliance_ip
  }
}
resource "azurerm_subnet_route_table_association" "this" {
  subnet_id      = var.subnet_id
  route_table_id = azurerm_route_table.this.id
}
