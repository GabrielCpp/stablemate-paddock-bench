provider "aws" {
  region                      = var.aws_region
  access_key                  = "test"
  secret_key                  = "test"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true
  skip_region_validation      = true
  s3_use_path_style           = true

  endpoints {
    dynamodb         = var.aws_endpoint
    ec2              = var.aws_endpoint
    ecs              = var.aws_endpoint
    events           = var.aws_endpoint
    iam              = var.aws_endpoint
    servicediscovery = var.aws_endpoint
    sqs              = var.aws_endpoint
    sts              = var.aws_endpoint
  }
}
