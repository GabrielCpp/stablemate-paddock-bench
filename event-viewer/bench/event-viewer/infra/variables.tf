variable "aws_endpoint" {
  description = "Base URL of the local AWS emulator."
  type        = string
  default     = "http://localhost:4566"
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "viewer_image" {
  description = "Image of the viewer, run once as `serve` and once as `handle`."
  type        = string
  default     = "event-viewer/viewer:latest"
}

variable "web_image" {
  type    = string
  default = "event-viewer/web:latest"
}

variable "auth0_domain" {
  type    = string
  default = "event-viewer.example.auth0.com"
}

variable "ld_sdk_key" {
  type      = string
  default   = "sdk-event-viewer-local"
  sensitive = true
}

variable "ld_client_id" {
  type    = string
  default = "env-local"
}
