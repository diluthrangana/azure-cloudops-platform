variable "name" {
  description = "Name."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9]{3,24}$", var.name))
    error_message = "Storage account names require 3-24 lowercase ASCII letters or digits."
  }
}
variable "resource_group_name" {
  description = "Resource group name."
  type        = string
}
variable "location" {
  description = "Location."
  type        = string
}
variable "tags" {
  description = "Tags."
  type        = map(string)
}
