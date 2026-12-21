variable "name" {
  description = "Name."
  type        = string
}
variable "resource_group_name" {
  description = "Resource group name."
  type        = string
}
variable "virtual_network_name" {
  description = "Virtual network name."
  type        = string
}
variable "remote_virtual_network_id" {
  description = "Remote virtual network id."
  type        = string
}
variable "allow_forwarded" {
  description = "Allow forwarded."
  type        = bool
  default     = false
}
