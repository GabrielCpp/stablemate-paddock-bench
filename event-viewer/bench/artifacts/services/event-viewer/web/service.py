from ostler.book import Entry, Service

service = Service(
    "web",
    about="Shows the newest events of the company to a signed-in reader.",
    app="web",
    entries=(
        Entry("ui", "page", address="web"),
        Entry("api", "http", address="web"),
        Entry("cli", "command", address="web"),
    ),
)
