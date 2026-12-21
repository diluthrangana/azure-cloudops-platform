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
variable "identity_id" {
  description = "Identity id."
  type        = string
}
variable "certificate_secret_id" {
  description = "Certificate secret id."
  type        = string
}
variable "hostname" {
  description = "Hostname."
  type        = string
}
variable "backend_ips" {
  description = "Backend ips."
  type        = list(string)
}
