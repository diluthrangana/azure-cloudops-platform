resource "azurerm_lb" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "Standard"
  frontend_ip_configuration {
    name                          = "private"
    subnet_id                     = var.subnet_id
    private_ip_address_allocation = "Static"
    private_ip_address            = var.private_ip
  }
  tags = var.tags
}
resource "azurerm_lb_backend_address_pool" "this" {
  name            = "apps"
  loadbalancer_id = azurerm_lb.this.id
}
resource "azurerm_network_interface_backend_address_pool_association" "this" {
  for_each                = var.backend_nic_ids
  network_interface_id    = each.value
  ip_configuration_name   = "primary"
  backend_address_pool_id = azurerm_lb_backend_address_pool.this.id
}
resource "azurerm_lb_probe" "this" {
  name                = "readiness"
  loadbalancer_id     = azurerm_lb.this.id
  protocol            = "Http"
  port                = 8000
  request_path        = "/ready"
  interval_in_seconds = 5
  number_of_probes    = 2
}
resource "azurerm_lb_rule" "this" {
  name                           = "private-app"
  loadbalancer_id                = azurerm_lb.this.id
  protocol                       = "Tcp"
  frontend_port                  = 8000
  backend_port                   = 8000
  frontend_ip_configuration_name = "private"
  backend_address_pool_ids       = [azurerm_lb_backend_address_pool.this.id]
  probe_id                       = azurerm_lb_probe.this.id
  disable_outbound_snat          = true
}
