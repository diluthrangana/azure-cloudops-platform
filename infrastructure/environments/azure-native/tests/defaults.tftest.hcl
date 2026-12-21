mock_provider "azurerm" {}
run "all_native_disabled" {
  command = plan
  assert {
    condition     = !output.enabled && length(module.application_gateway) == 0 && length(module.vpn_gateway) == 0 && length(module.nat_gateway) == 0 && length(module.bastion) == 0
    error_message = "All native resource modules must be disabled by default."
  }
}
run "reject_unreviewed_native" {
  command = plan
  variables { enabled = true }
  expect_failures = [terraform_data.approval]
}
