output "queue_url" {
  value = aws_sqs_queue.events.url
}

output "dead_letter_queue_url" {
  value = aws_sqs_queue.dead_letter.url
}

output "table_name" {
  value = aws_dynamodb_table.events.name
}

output "bus_name" {
  value = aws_cloudwatch_event_bus.company.name
}
