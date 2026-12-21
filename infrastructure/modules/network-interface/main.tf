resource "azurerm_network_interface" "this" {
  name                  = var.name
  location              = var.location
  resource_group_name   = var.resource_group_name
  ip_forwarding_enabled = var.ip_forwarding
  tags                  = var.tags
  ip_configuration {
    name                          = "primary"
    subnet_id                     = var.subnet_id
    private_ip_address_allocation = "Static"
    private_ip_address            = var.private_ip
    public_ip_address_id          = var.public_ip_id
  }
}
