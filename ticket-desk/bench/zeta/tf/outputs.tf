output "event_bus_name" {
  value = aws_cloudwatch_event_bus.zeta.name
}

output "queue_urls" {
  value = { for name, queue in aws_sqs_queue.consumer : name => queue.url }
}

output "attachments_bucket" {
  value = aws_s3_bucket.attachments.bucket
}

output "stream_arns" {
  value = { for name, table in aws_dynamodb_table.table : name => table.stream_arn if table.stream_enabled }
}

output "service_role_arns" {
  value = { for name, role in aws_iam_role.service : name => role.arn }
}
