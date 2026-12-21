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
variable "rules" {
  description = "Rules."
  type        = map(object({ priority = number, direction = string, access = string, protocol = string, source = string, destination = string, port = string }))
}
variable "subnet_id" {
  description = "Subnet id."
  type        = string
}
