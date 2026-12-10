locals {
  service_accounts = toset(keys(local.releases))

  table_arns = merge(
    { for name, table in aws_dynamodb_table.table : name => table.arn },
    { checkpoints = aws_dynamodb_table.checkpoints.arn },
  )

  table_access = {
    ticket-api             = ["tickets"]
    user-api               = ["users", "teams"]
    notifications-api      = ["notifications", "devices"]
    asset-api              = ["assets"]
    sla-api                = ["sla_timers", "sla_policies"]
    knowledge-api          = ["articles"]
    attachment-api         = ["attachments"]
    audit-api              = ["audit_events"]
    reporting-api          = ["reports"]
    ticket-autoclose       = ["tickets"]
    dynamostream-tickets   = ["tickets", "checkpoints"]
    dynamostream-users     = ["checkpoints"]
    dynamostream-assets    = ["checkpoints"]
    notifications-dispatch = ["notifications", "devices"]
    sla-clock              = ["sla_timers", "sla_policies"]
    sla-escalate           = ["sla_timers", "sla_policies"]
    knowledge-links        = ["articles"]
    attachment-scan        = ["attachments"]
    audit-ingest           = ["audit_events"]
    reporting-scheduler    = ["reports"]
  }

  stream_tables = {
    dynamostream-tickets = "tickets"
    dynamostream-users   = "users"
    dynamostream-assets  = "assets"
  }

  queue_access = {
    notifications-dispatch = "notifications"
    sla-clock              = "sla"
    sla-escalate           = "sla-escalate"
    knowledge-links        = "knowledge"
    attachment-scan        = "attachment"
    audit-ingest           = "audit"
  }

  bus_publishers = [
    "notifications-api",
    "notifications-dispatch",
    "dynamostream-tickets",
    "dynamostream-users",
    "dynamostream-assets",
    "sla-clock",
    "attachment-api",
    "attachment-scan",
    "reporting-scheduler",
  ]

  bucket_access = ["attachment-api", "attachment-scan"]
}

data "aws_iam_policy_document" "assume" {
  for_each = local.service_accounts

  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [var.oidc_provider_arn]
    }

    condition {
      test     = "StringEquals"
      variable = "${var.oidc_provider_url}:sub"
      values   = ["system:serviceaccount:${var.namespace}:${each.value}"]
    }

    condition {
      test     = "StringEquals"
      variable = "${var.oidc_provider_url}:aud"
      values   = ["sts.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "service" {
  for_each = local.service_accounts

  name               = "zeta-${each.key}-${var.environment}"
  assume_role_policy = data.aws_iam_policy_document.assume[each.key].json
}

data "aws_iam_policy_document" "tables" {
  for_each = local.table_access

  statement {
    effect = "Allow"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:PutItem",
      "dynamodb:UpdateItem",
      "dynamodb:DeleteItem",
      "dynamodb:Query",
      "dynamodb:Scan",
      "dynamodb:TransactWriteItems",
    ]
    resources = flatten([
      for table in each.value : [local.table_arns[table], "${local.table_arns[table]}/index/*"]
    ])
  }
}

resource "aws_iam_role_policy" "tables" {
  for_each = local.table_access

  name   = "tables"
  role   = aws_iam_role.service[each.key].id
  policy = data.aws_iam_policy_document.tables[each.key].json
}

data "aws_iam_policy_document" "stream_read" {
  for_each = local.stream_tables

  statement {
    effect = "Allow"
    actions = [
      "dynamodb:DescribeStream",
      "dynamodb:GetRecords",
      "dynamodb:GetShardIterator",
      "dynamodb:ListStreams",
    ]
    resources = [
      aws_dynamodb_table.table[each.value].stream_arn,
      "${aws_dynamodb_table.table[each.value].arn}/stream/*",
    ]
  }
}

resource "aws_iam_role_policy" "stream_read" {
  for_each = local.stream_tables

  name   = "stream"
  role   = aws_iam_role.service[each.key].id
  policy = data.aws_iam_policy_document.stream_read[each.key].json
}

data "aws_iam_policy_document" "queue_consumer" {
  for_each = local.queue_access

  statement {
    effect    = "Allow"
    actions   = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:ChangeMessageVisibility", "sqs:GetQueueAttributes"]
    resources = [aws_sqs_queue.consumer[each.value].arn]
  }
}

resource "aws_iam_role_policy" "queue_consumer" {
  for_each = local.queue_access

  name   = "queue"
  role   = aws_iam_role.service[each.key].id
  policy = data.aws_iam_policy_document.queue_consumer[each.key].json
}

data "aws_iam_policy_document" "bus_publisher" {
  statement {
    effect    = "Allow"
    actions   = ["events:PutEvents"]
    resources = [aws_cloudwatch_event_bus.zeta.arn]
  }
}

resource "aws_iam_role_policy" "bus_publisher" {
  for_each = toset(local.bus_publishers)

  name   = "bus"
  role   = aws_iam_role.service[each.key].id
  policy = data.aws_iam_policy_document.bus_publisher.json
}

data "aws_iam_policy_document" "bucket" {
  statement {
    effect    = "Allow"
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
    resources = ["${aws_s3_bucket.attachments.arn}/*"]
  }
}

resource "aws_iam_role_policy" "bucket" {
  for_each = toset(local.bucket_access)

  name   = "bucket"
  role   = aws_iam_role.service[each.key].id
  policy = data.aws_iam_policy_document.bucket.json
}
