output "profile" {
  description = "Requested profile; never evidence of deployment."
  value       = var.profile
}
output "inventory" {
  description = "Private inventory; retain outside Git and public logs."
  sensitive   = true
  value = { for name, host in local.hosts : name => {
    client = host.client, role = host.role, private_ip = host.ip, vm_id = module.vms[name].id
  } }
}
output "planned_client_count" {
  description = "Number of configured clients in enabled composition."
  value       = length(local.clients)
}
