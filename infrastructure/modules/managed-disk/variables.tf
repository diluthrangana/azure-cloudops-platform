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
variable "virtual_machine_id" {
  description = "Virtual machine id."
  type        = string
}
variable "size_gb" {
  description = "Size gb."
  type        = number
  default     = 16
}
