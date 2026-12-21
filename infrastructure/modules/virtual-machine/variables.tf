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
variable "nic_id" {
  description = "Nic id."
  type        = string
}
variable "size" {
  description = "Size."
  type        = string
}
variable "admin_username" {
  description = "Admin username."
  type        = string
  default     = "acopsadmin"
}
variable "ssh_public_key" {
  description = "Ssh public key."
  type        = string
}
variable "image_version" {
  description = "Image version."
  type        = string
}
