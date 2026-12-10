variable "aws_endpoint" {
  description = "Base URL of the local AWS emulator."
  type        = string
  default     = "http://localhost:4566"
}

variable "aws_region" {
  type    = string
  default = "us-east-1"
}
