from ostler.book import Entry, Service

service = Service(
    "viewer",
    about="Keeps every event of the company bus and lists the newest ones.",
    app="viewer",
    entries=(
        Entry("api", "http", address="viewer"),
        Entry("queue", "event", address="events-queue"),
        Entry("cli", "command", address="viewer"),
    ),
)
