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
variable "public_ip_id" {
  description = "Public ip id."
  type        = string
  default     = null
}
variable "ip_forwarding" {
  description = "Ip forwarding."
  type        = bool
  default     = false
}
