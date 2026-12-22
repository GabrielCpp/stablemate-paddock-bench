from ostler.servicebook import Entry, Service

api_entry = Entry("api", "http", address="viewer")
queue_entry = Entry("queue", "event", address="events-queue")
cli_entry = Entry("cli", "command", address="viewer")

service = Service("viewer", about="Keeps every event of the company bus and lists the newest ones.", app="viewer",
                  entries=(api_entry, queue_entry, cli_entry), format=1)
