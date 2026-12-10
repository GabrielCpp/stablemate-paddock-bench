variable "environment" {
  type        = string
  description = "Environment name, used as a suffix on every resource"
}

variable "region" {
  type    = string
  default = "us-east-1"
}

variable "cluster_name" {
  type = string
}

variable "cluster_endpoint" {
  type = string
}

variable "cluster_ca_certificate" {
  type = string
}

variable "oidc_provider_arn" {
  type        = string
  description = "ARN of the cluster's IAM OIDC provider, used for service account roles"
}

variable "oidc_provider_url" {
  type        = string
  description = "Issuer URL of the cluster's IAM OIDC provider, without the scheme"
}

variable "namespace" {
  type    = string
  default = "zeta"
}

variable "image_registry" {
  type    = string
  default = "example.com/zeta"
}

variable "image_tag" {
  type = string
}

variable "idp_issuer" {
  type        = string
  description = "Issuer URL of the company OpenID Connect provider"
}

variable "idp_audience" {
  type    = string
  default = "zeta"
}

variable "messaging_api_url" {
  type = string
}

variable "push_api_url" {
  type = string
}

variable "company_tz" {
  type    = string
  default = "Europe/Paris"
}

variable "replicas" {
  type    = number
  default = 2
}

variable "autoclose_after" {
  type    = string
  default = "72h"
}
