locals {
  consumers = {
    notifications = {
      sources = ["zeta.dynamostream", "zeta.sla", "zeta.reporting", "zeta.notifications"]
      details = ["ticket.changed", "asset.changed", "sla.breach_warning", "sla.breached", "report.ready", "notification.requested"]
    }
    sla = {
      sources = ["zeta.dynamostream"]
      details = ["ticket.changed"]
    }
    sla-escalate = {
      sources = ["zeta.sla"]
      details = ["sla.breached"]
    }
    knowledge = {
      sources = ["zeta.dynamostream"]
      details = ["ticket.changed"]
    }
    attachment = {
      sources = ["zeta.attachment"]
      details = ["Object Created"]
    }
    audit = {
      sources = ["zeta.dynamostream", "zeta.sla", "zeta.reporting", "zeta.notifications"]
      details = ["ticket.changed", "user.changed", "asset.changed", "sla.breach_warning", "sla.breached", "notification.sent", "report.ready"]
    }
  }
}

resource "aws_cloudwatch_event_bus" "zeta" {
  name = "ticket-desk-${var.environment}"
}

resource "aws_sqs_queue" "dlq" {
  for_each = local.consumers

  name                      = "zeta-${each.key}-dlq-${var.environment}"
  message_retention_seconds = 1209600
}

resource "aws_sqs_queue" "consumer" {
  for_each = local.consumers

  name                       = "zeta-${each.key}-${var.environment}"
  visibility_timeout_seconds = 60

  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dlq[each.key].arn
    maxReceiveCount     = 5
  })
}

resource "aws_cloudwatch_event_rule" "consumer" {
  for_each = local.consumers

  name           = "to-${each.key}-${var.environment}"
  event_bus_name = aws_cloudwatch_event_bus.zeta.name

  event_pattern = jsonencode({
    source        = each.value.sources
    "detail-type" = each.value.details
  })
}

resource "aws_cloudwatch_event_target" "consumer" {
  for_each = local.consumers

  rule           = aws_cloudwatch_event_rule.consumer[each.key].name
  event_bus_name = aws_cloudwatch_event_bus.zeta.name
  target_id      = "queue"
  arn            = aws_sqs_queue.consumer[each.key].arn
}

resource "aws_s3_bucket" "attachments" {
  bucket = "zeta-attachments-${var.environment}"
}

resource "aws_s3_bucket_public_access_block" "attachments" {
  bucket                  = aws_s3_bucket.attachments.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_notification" "attachments" {
  bucket      = aws_s3_bucket.attachments.id
  eventbridge = true
}

resource "aws_cloudwatch_event_rule" "objects" {
  name = "s3-objects-to-attachment-${var.environment}"

  event_pattern = jsonencode({
    source        = ["aws.s3"]
    "detail-type" = ["Object Created"]
    detail        = { bucket = { name = [aws_s3_bucket.attachments.bucket] } }
  })
}

resource "aws_cloudwatch_event_target" "objects" {
  rule      = aws_cloudwatch_event_rule.objects.name
  target_id = "queue"
  arn       = aws_sqs_queue.consumer["attachment"].arn
}

data "aws_iam_policy_document" "consumer_queue" {
  for_each = local.consumers

  statement {
    effect    = "Allow"
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.consumer[each.key].arn]

    principals {
      type        = "Service"
      identifiers = ["events.amazonaws.com"]
    }

    condition {
      test     = "ArnEquals"
      variable = "aws:SourceArn"
      values = compact([
        aws_cloudwatch_event_rule.consumer[each.key].arn,
        each.key == "attachment" ? aws_cloudwatch_event_rule.objects.arn : "",
      ])
    }
  }
}

resource "aws_sqs_queue_policy" "consumer" {
  for_each = local.consumers

  queue_url = aws_sqs_queue.consumer[each.key].id
  policy    = data.aws_iam_policy_document.consumer_queue[each.key].json
}
