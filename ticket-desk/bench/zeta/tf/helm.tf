locals {
  common_env = merge(
    {
      AWS_REGION               = var.region
      EVENT_BUS_NAME           = aws_cloudwatch_event_bus.zeta.name
      OIDC_ISSUER              = var.idp_issuer
      OIDC_AUDIENCE            = var.idp_audience
      S3_BUCKET_ATTACHMENTS    = aws_s3_bucket.attachments.bucket
      COMPANY_TZ               = var.company_tz
      DYNAMO_TABLE_CHECKPOINTS = aws_dynamodb_table.checkpoints.name
    },
    { for name, table in aws_dynamodb_table.table : "DYNAMO_TABLE_${upper(name)}" => table.name },
    { for name, queue in aws_sqs_queue.consumer : "QUEUE_URL_${upper(replace(name, "-", "_"))}" => queue.url },
    {
      TICKET_API_ADDR         = "ticket-api:50051"
      USER_API_ADDR           = "user-api:50052"
      NOTIFICATIONS_API_ADDR  = "notifications-api:50053"
      ASSET_API_ADDR          = "asset-api:50054"
      SLA_API_ADDR            = "sla-api:50055"
      KNOWLEDGE_API_ADDR      = "knowledge-api:50056"
      ATTACHMENT_API_ADDR     = "attachment-api:50057"
      AUDIT_API_ADDR          = "audit-api:50058"
      REPORTING_API_ADDR      = "reporting-api:50059"
      MOBILE_GATEWAY_API_ADDR = "mobile-gateway-api:50060"
    },
  )

  releases = {
    ticket-api = {
      replicas = var.replicas
      image    = "ticket"
      env      = tomap({})
    }
    user-api = {
      replicas = var.replicas
      image    = "user"
      env      = tomap({})
    }
    notifications-api = {
      replicas = var.replicas
      image    = "notifications"
      env      = tomap({})
    }
    asset-api = {
      replicas = var.replicas
      image    = "asset"
      env      = tomap({})
    }
    sla-api = {
      replicas = var.replicas
      image    = "sla"
      env      = tomap({})
    }
    knowledge-api = {
      replicas = var.replicas
      image    = "knowledge"
      env      = tomap({})
    }
    attachment-api = {
      replicas = var.replicas
      image    = "attachment"
      env      = tomap({})
    }
    audit-api = {
      replicas = var.replicas
      image    = "audit"
      env      = tomap({})
    }
    reporting-api = {
      replicas = var.replicas
      image    = "reporting"
      env      = tomap({})
    }
    mobile-gateway-api = {
      replicas = var.replicas
      image    = "mobile-gateway"
      env      = tomap({})
    }
    ticket-autoclose = {
      replicas = 1
      image    = "ticket"
      env      = tomap({ TICKET_AUTOCLOSE_AFTER = var.autoclose_after })
    }
    dynamostream-tickets = {
      replicas = 1
      image    = "dynamostream"
      env      = tomap({})
    }
    dynamostream-users = {
      replicas = 1
      image    = "dynamostream"
      env      = tomap({})
    }
    dynamostream-assets = {
      replicas = 1
      image    = "dynamostream"
      env      = tomap({})
    }
    notifications-dispatch = {
      replicas = var.replicas
      image    = "notifications"
      env      = tomap({
        MESSAGING_API_URL = var.messaging_api_url
        PUSH_API_URL      = var.push_api_url
      })
    }
    sla-clock = {
      replicas = 1
      image    = "sla"
      env      = tomap({})
    }
    sla-escalate = {
      replicas = 1
      image    = "sla"
      env      = tomap({})
    }
    knowledge-links = {
      replicas = 1
      image    = "knowledge"
      env      = tomap({})
    }
    attachment-scan = {
      replicas = 1
      image    = "attachment"
      env      = tomap({})
    }
    audit-ingest = {
      replicas = 1
      image    = "audit"
      env      = tomap({})
    }
    reporting-scheduler = {
      replicas = 1
      image    = "reporting"
      env      = tomap({})
    }
  }
}

resource "helm_release" "service" {
  for_each = local.releases

  name             = each.key
  namespace        = var.namespace
  create_namespace = true
  chart            = "${path.module}/../charts/${each.key}"

  values = [yamlencode({
    replicaCount = each.value.replicas
    image = {
      repository = "${var.image_registry}/${each.value.image}"
      tag        = var.image_tag
    }
    serviceAccount = {
      annotations = {
        "eks.amazonaws.com/role-arn" = aws_iam_role.service[each.key].arn
      }
    }
    env = merge(local.common_env, each.value.env)
  })]

  depends_on = [
    aws_iam_role_policy.tables,
    aws_iam_role_policy.stream_read,
    aws_iam_role_policy.queue_consumer,
    aws_iam_role_policy.bus_publisher,
    aws_iam_role_policy.bucket,
    aws_cloudwatch_event_target.consumer,
  ]
}
