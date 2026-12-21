resource "azurerm_public_ip" "this" {
  name                = "${var.name}-ip"
  resource_group_name = var.resource_group_name
  location            = var.location
  allocation_method   = "Static"
  sku                 = "Standard"
  zones               = ["1", "2", "3"]
  tags                = var.tags
}
resource "azurerm_virtual_network_gateway" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  type                = "Vpn"
  vpn_type            = "RouteBased"
  active_active       = false
  bgp_enabled         = false
  sku                 = "VpnGw1AZ"
  ip_configuration {
    name                          = "primary"
    subnet_id                     = var.subnet_id
    public_ip_address_id          = azurerm_public_ip.this.id
    private_ip_address_allocation = "Dynamic"
  }
  vpn_client_configuration {
    address_space        = ["172.16.100.0/24"]
    vpn_client_protocols = ["OpenVPN"]
    vpn_auth_types       = ["Certificate"]
    root_certificate {
      name             = "approved-public-root"
      public_cert_data = var.root_certificate
    }
  }
  tags = var.tags
}
