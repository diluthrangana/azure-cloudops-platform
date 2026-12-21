variable "name" {
  description = "Name."
  type        = string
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
variable "vm_id" {
  description = "Vm id."
  type        = string
}
