variable "enabled" {
  description = "Explicit reviewed enabled; no implicit approval."
  type        = bool
  default     = false
}
variable "approval_reference" {
  description = "Explicit reviewed approval reference; no implicit approval."
  type        = string
  default     = ""
}
variable "name" {
  description = "Explicit reviewed name; no implicit approval."
  type        = string
  default     = "acops-lab-native"
}
variable "resource_group_name" {
  description = "Explicit reviewed resource group name; no implicit approval."
  type        = string
  default     = ""
}
variable "location" {
  description = "Explicit reviewed location; no implicit approval."
  type        = string
  default     = ""
}
variable "tags" {
  description = "Explicit reviewed tags; no implicit approval."
  type        = map(string)
  default     = { project = "azurecloudops", environment = "lab", owner = "portfolio-operator" }
}
variable "features" {
  description = "Explicit reviewed features; no implicit approval."
  type        = set(string)
  default     = []
}
variable "subnet_id" {
  description = "Explicit reviewed subnet id; no implicit approval."
  type        = string
  default     = ""
}
variable "tenant_id" {
  description = "Explicit reviewed tenant id; no implicit approval."
  type        = string
  default     = ""
}
variable "private_ip" {
  description = "Explicit reviewed private ip; no implicit approval."
  type        = string
  default     = ""
}
variable "backend_nic_ids" {
  description = "Explicit reviewed backend nic ids; no implicit approval."
  type        = map(string)
  default     = {}
}
variable "root_certificate" {
  description = "Explicit reviewed root certificate; no implicit approval."
  type        = string
  default     = ""
}
variable "identity_id" {
  description = "Explicit reviewed identity id; no implicit approval."
  type        = string
  default     = ""
}
variable "certificate_secret_id" {
  description = "Explicit reviewed certificate secret id; no implicit approval."
  type        = string
  default     = ""
}
variable "hostname" {
  description = "Explicit reviewed hostname; no implicit approval."
  type        = string
  default     = ""
}
variable "backend_ips" {
  description = "Explicit reviewed backend ips; no implicit approval."
  type        = list(string)
  default     = []
}
variable "vm_id" {
  description = "Explicit reviewed vm id; no implicit approval."
  type        = string
  default     = ""
}
