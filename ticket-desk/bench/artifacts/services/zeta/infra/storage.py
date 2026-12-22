from ostler.servicebook import Resource


class TicketsTable(Resource):
    """Keeps the tickets, their comments and their history."""

    kind = "table"
    source = "tf/dynamodb.tf::aws_dynamodb_table.table"


class ArticlesTable(Resource):
    """Keeps the help articles and who rated them."""

    kind = "table"
    source = "tf/dynamodb.tf::aws_dynamodb_table.table"


class AssetsTable(Resource):
    """Keeps the devices of the company and who holds them."""

    kind = "table"
    source = "tf/dynamodb.tf::aws_dynamodb_table.table"


class AttachmentsTable(Resource):
    """Keeps what is known of each file sent with a ticket."""

    kind = "table"
    source = "tf/dynamodb.tf::aws_dynamodb_table.table"
