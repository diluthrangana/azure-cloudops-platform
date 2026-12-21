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
variable "subnet_id" {
  description = "Subnet id."
  type        = string
}
variable "root_certificate" {
  description = "Root certificate."
  type        = string
}
