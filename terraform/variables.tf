variable "region" {
  type    = string
  default = "eu-west-3"
}
variable "project" {
  type    = string
  default = "cloudsoc"
}
variable "alert_email" {
  type    = string
  default = ""
}
variable "budget_limit_usd" {
  type    = number
  default = 10
}
variable "admin_cidr" {
  type = string
  validation {
    condition     = can(cidrnetmask(var.admin_cidr)) && endswith(var.admin_cidr, "/32")
    error_message = "Une seule IPv4 /32 est autorisée."
  }
}
variable "ssh_public_key" {
  type = string
  validation {
    condition     = startswith(var.ssh_public_key, "ssh-ed25519 ")
    error_message = "Clé publique ED25519 requise."
  }
}
