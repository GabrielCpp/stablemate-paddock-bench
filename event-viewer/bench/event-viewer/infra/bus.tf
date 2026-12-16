resource "aws_cloudwatch_event_bus" "company" {
  name = "company-bus"
}

resource "aws_sqs_queue" "dead_letter" {
  name = "event-viewer-dead-letter"
}

resource "aws_sqs_queue" "events" {
  name                       = "event-viewer-events"
  visibility_timeout_seconds = 5
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dead_letter.arn
    maxReceiveCount     = 1
  })
}

resource "aws_cloudwatch_event_rule" "all" {
  name           = "all-events"
  event_bus_name = aws_cloudwatch_event_bus.company.name
  event_pattern  = jsonencode({ source = [{ prefix = "" }] })
}

resource "aws_cloudwatch_event_target" "events_queue" {
  rule           = aws_cloudwatch_event_rule.all.name
  event_bus_name = aws_cloudwatch_event_bus.company.name
  target_id      = "event-viewer-events"
  arn            = aws_sqs_queue.events.arn
}

resource "aws_sqs_queue_policy" "events" {
  queue_url = aws_sqs_queue.events.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "events.amazonaws.com" }
      Action    = "sqs:SendMessage"
      Resource  = aws_sqs_queue.events.arn
      Condition = { ArnEquals = { "aws:SourceArn" = aws_cloudwatch_event_rule.all.arn } }
    }]
  })
}
