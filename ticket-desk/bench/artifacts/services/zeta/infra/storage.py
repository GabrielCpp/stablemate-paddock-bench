from ostler.servicebook import Resource


class TicketsTable(Resource):
    """Keeps the tickets, their comments and their history."""

    kind = "table"
    source = "tf/dynamodb.tf::aws_dynamodb_table.table"
