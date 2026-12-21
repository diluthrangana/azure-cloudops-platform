provider "azurerm" {
  features {}
  resource_provider_registrations = "none"
  # Supply identity privately only for a separately approved authenticated plan.
  # No backend is bootstrapped and no provider registration is performed.
}
