from ostler.book import Entry, Service

service = Service(
    "evctl",
    about="Lists and sends events from a terminal.",
    app="evctl",
    entries=(Entry("cli", "command", address="evctl"),),
)
