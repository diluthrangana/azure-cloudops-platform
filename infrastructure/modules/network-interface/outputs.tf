output "id" {
  description = "Id."
  value       = azurerm_network_interface.this.id
}
output "private_ip" {
  description = "Private ip."
  value       = azurerm_network_interface.this.private_ip_address
}
