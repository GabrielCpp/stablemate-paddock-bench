locals {
  tables = {
    tickets = {
      stream  = true
      indexes = [{ name = "customer", range = true }, { name = "status", range = true }, { name = "assignee", range = true }, { name = "team", range = true }]
    }
    users = {
      stream  = true
      indexes = [{ name = "role", range = true }, { name = "email", range = false }]
    }
    teams = {
      stream  = false
      indexes = []
    }
    notifications = {
      stream  = false
      indexes = []
    }
    devices = {
      stream  = false
      indexes = []
    }
    assets = {
      stream  = true
      indexes = [{ name = "holder", range = true }, { name = "tag", range = false }, { name = "status", range = true }]
    }
    sla_timers = {
      stream  = false
      indexes = []
    }
    sla_policies = {
      stream  = false
      indexes = []
    }
    articles = {
      stream  = false
      indexes = [{ name = "status", range = true }, { name = "category", range = true }]
    }
    attachments = {
      stream  = false
      indexes = [{ name = "owner", range = true }, { name = "key", range = false }]
    }
    audit_events = {
      stream  = false
      indexes = [{ name = "actor", range = true }, { name = "day", range = true }]
    }
    reports = {
      stream  = false
      indexes = []
    }
  }
}

resource "aws_dynamodb_table" "table" {
  for_each = local.tables

  name             = "${each.key}-${var.environment}"
  billing_mode     = "PAY_PER_REQUEST"
  hash_key         = "pk"
  range_key        = "sk"
  stream_enabled   = each.value.stream
  stream_view_type = each.value.stream ? "NEW_AND_OLD_IMAGES" : null

  attribute {
    name = "pk"
    type = "S"
  }

  attribute {
    name = "sk"
    type = "S"
  }

  dynamic "attribute" {
    for_each = toset(flatten([for index in each.value.indexes : index.range ? ["${index.name}_pk", "${index.name}_sk"] : ["${index.name}_pk"]]))
    content {
      name = attribute.value
      type = "S"
    }
  }

  dynamic "global_secondary_index" {
    for_each = { for index in each.value.indexes : index.name => index }
    content {
      name            = global_secondary_index.key
      hash_key        = "${global_secondary_index.key}_pk"
      range_key       = global_secondary_index.value.range ? "${global_secondary_index.key}_sk" : null
      projection_type = "ALL"
    }
  }

  point_in_time_recovery {
    enabled = true
  }
}

resource "aws_dynamodb_table" "checkpoints" {
  name         = "checkpoints-${var.environment}"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "PK"

  attribute {
    name = "PK"
    type = "S"
  }
}
