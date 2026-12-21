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
variable "private_ip" {
  description = "Private ip."
  type        = string
}
variable "backend_nic_ids" {
  description = "Backend nic ids."
  type        = map(string)
}
