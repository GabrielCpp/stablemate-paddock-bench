resource "aws_ecs_cluster" "event_viewer" {
  name = "event-viewer"
}

resource "aws_service_discovery_http_namespace" "event_viewer" {
  name = "event-viewer"
}

data "aws_vpc" "default" {
  default = true
}

data "aws_subnets" "default" {
  filter {
    name   = "vpc-id"
    values = [data.aws_vpc.default.id]
  }
}

locals {
  deployments = {
    viewer-serve = {
      image   = var.viewer_image
      command = ["serve"]
      role    = aws_iam_role.viewer_serve.arn
      port    = 8080
      public  = false
      environment = {
        AWS_REGION   = var.aws_region
        EVENTS_TABLE = aws_dynamodb_table.events.name
        AUTH0_DOMAIN = var.auth0_domain
        LD_SDK_KEY   = var.ld_sdk_key
      }
    }
    viewer-handle = {
      image   = var.viewer_image
      command = ["handle"]
      role    = aws_iam_role.viewer_handle.arn
      port    = null
      public  = false
      environment = {
        AWS_REGION       = var.aws_region
        EVENTS_TABLE     = aws_dynamodb_table.events.name
        EVENTS_QUEUE_URL = aws_sqs_queue.events.url
      }
    }
    web = {
      image   = var.web_image
      command = null
      role    = null
      port    = 8080
      public  = true
      environment = {
        PORT            = "8080"
        VIEWER_URL      = "http://viewer-serve:8080"
        AUTH0_DOMAIN    = var.auth0_domain
        AUTH0_CLIENT_ID = "event-viewer-web"
        AUTH0_AUDIENCE  = "event-viewer-api"
        LD_CLIENT_ID    = var.ld_client_id
      }
    }
  }
}

resource "aws_ecs_task_definition" "deployed" {
  for_each                 = local.deployments
  family                   = each.key
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 256
  memory                   = 512
  task_role_arn            = each.value.role
  execution_role_arn       = aws_iam_role.execution.arn
  container_definitions = jsonencode([merge(
    {
      name        = each.key
      image       = each.value.image
      essential   = true
      environment = [for name, value in each.value.environment : { name = name, value = value }]
    },
    each.value.command == null ? {} : { command = each.value.command },
    each.value.port == null ? {} : { portMappings = [{ name = "http", containerPort = each.value.port, protocol = "tcp" }] },
  )])
}

resource "aws_ecs_service" "deployed" {
  for_each        = local.deployments
  name            = each.key
  cluster         = aws_ecs_cluster.event_viewer.id
  task_definition = aws_ecs_task_definition.deployed[each.key].arn
  launch_type     = "FARGATE"
  desired_count   = 1

  network_configuration {
    subnets          = data.aws_subnets.default.ids
    assign_public_ip = each.value.public
  }

  service_connect_configuration {
    enabled   = true
    namespace = aws_service_discovery_http_namespace.event_viewer.arn

    dynamic "service" {
      for_each = each.value.port == null ? [] : [each.value.port]
      content {
        port_name = "http"
        client_alias {
          dns_name = each.key
          port     = service.value
        }
      }
    }
  }
}
