variable "name" {
  description = "Name."
  type        = string
}
variable "resource_group_name" {
  description = "Resource group name."
  type        = string
}
variable "tags" {
  description = "Tags."
  type        = map(string)
}
variable "vnet_ids" {
  description = "Vnet ids."
  type        = map(string)
}
variable "records" {
  description = "Records."
  type        = map(string)
  default     = {}
}
