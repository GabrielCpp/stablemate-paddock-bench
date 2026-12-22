from ostler.servicebook import Resource


class LedgerFile(Resource):
    """Keeps every claim and the next claim number in one JSON file on the desk's own volume."""

    kind = "file"
    source = "app/api/store.go::Store"
