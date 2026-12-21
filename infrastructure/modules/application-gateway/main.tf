resource "azurerm_public_ip" "this" {
  name                = "${var.name}-ip"
  resource_group_name = var.resource_group_name
  location            = var.location
  allocation_method   = "Static"
  sku                 = "Standard"
  tags                = var.tags
}
resource "azurerm_application_gateway" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  sku {
    name     = "Standard_v2"
    tier     = "Standard_v2"
    capacity = 1
  }
  identity {
    type         = "UserAssigned"
    identity_ids = [var.identity_id]
  }
  gateway_ip_configuration {
    name      = "primary"
    subnet_id = var.subnet_id
  }
  frontend_ip_configuration {
    name                 = "public"
    public_ip_address_id = azurerm_public_ip.this.id
  }
  frontend_port {
    name = "https"
    port = 443
  }
  ssl_policy {
    policy_type = "Predefined"
    policy_name = "AppGwSslPolicy20220101S"
  }
  ssl_certificate {
    name                = "approved-tls"
    key_vault_secret_id = var.certificate_secret_id
  }
  backend_address_pool {
    name         = "public-client-a"
    ip_addresses = var.backend_ips
  }
  backend_http_settings {
    name                  = "app"
    cookie_based_affinity = "Disabled"
    port                  = 8000
    protocol              = "Http"
    request_timeout       = 10
    probe_name            = "ready"
  }
  probe {
    name                = "ready"
    protocol            = "Http"
    host                = "127.0.0.1"
    path                = "/ready"
    interval            = 30
    timeout             = 5
    unhealthy_threshold = 3
    match { status_code = ["200"] }
  }
  http_listener {
    name                           = "client-a-only"
    frontend_ip_configuration_name = "public"
    frontend_port_name             = "https"
    protocol                       = "Https"
    host_name                      = var.hostname
    require_sni                    = true
    ssl_certificate_name           = "approved-tls"
  }
  request_routing_rule {
    name                       = "client-a"
    priority                   = 100
    rule_type                  = "Basic"
    http_listener_name         = "client-a-only"
    backend_address_pool_name  = "public-client-a"
    backend_http_settings_name = "app"
  }
  tags = var.tags
}
