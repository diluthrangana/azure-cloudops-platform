mock_provider "azurerm" {}

run "disabled_by_default" {
  command = plan
  assert {
    condition     = output.planned_client_count == 0 && length(module.vms) == 0 && length(module.public_ip) == 0
    error_message = "Default composition must not contain billable Azure resources."
  }
}
run "reject_unguarded_enablement" {
  command = plan
  variables {
    enabled = true
  }
  expect_failures = [terraform_data.approval]
}
run "reject_overlapping_clients" {
  command = plan
  variables {
    clients = {
      client-a = { vnet_cidr = "10.1.0.0/16", app_cidr = "10.1.1.0/24", db_cidr = "10.1.2.0/24", app_count = 1, public = true }
      client-b = { vnet_cidr = "10.1.0.0/16", app_cidr = "10.1.3.0/24", db_cidr = "10.1.4.0/24", app_count = 1, public = false }
    }
  }
  expect_failures = [var.clients]
}

run "enabled_core_policy" {
  command = plan
  variables {
    enabled            = true
    profile            = "azure-core"
    approval_reference = "MOCK-ONLY-NOT-A-DEPLOYMENT-APPROVAL"
    location           = "uksouth"
    vm_size            = "Standard_B1s"
    image_version      = "24.04.202601010"
    admin_source_cidr  = "192.0.2.0/24"
    # Synthetic invalid-for-authentication public fixture; no private counterpart.
    ssh_public_key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA synthetic-mock"
  }
  assert {
    condition     = length(module.vms) == 5 && length(module.public_ip) == 1
    error_message = "Full mock core must have five private client VMs and one hub public IP."
  }
  assert {
    condition     = alltrue([for nic in module.nics : nic.public_ip_id == null])
    error_message = "Client NICs must never receive a public IP."
  }
  assert {
    condition = alltrue([for nsg in module.tier_nsgs :
      nsg.rules.deny_in.priority < 65000 && nsg.rules.deny_out.priority < 65000 &&
      nsg.rules.ssh.source == "10.0.1.4/32"
    ])
    error_message = "Explicit denies must precede Azure defaults and SSH must originate at the hub."
  }
  assert {
    condition     = module.hub_nsg[0].rules["client-a-app"].priority < module.hub_nsg[0].rules.block_clients.priority
    error_message = "Authorized hub backend traffic must precede the broad outbound deny."
  }
}
