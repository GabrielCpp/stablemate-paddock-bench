from ostler.book import Answer, Endpoint

class ReadHealth(Endpoint):
    """Tells the platform that the API is up. It asks nothing of the table."""
    route = "GET /healthz"
    answers = (Answer(200, {"status": "ok"}),)
    source = "viewer/server.go::Routes"
