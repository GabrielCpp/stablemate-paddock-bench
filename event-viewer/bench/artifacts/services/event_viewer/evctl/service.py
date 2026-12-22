from ostler.servicebook import Entry, Service

cli_entry = Entry("cli", "command", address="evctl")

service = Service("evctl", about="Lists and sends events from a terminal.", app="evctl",
                  entries=(cli_entry,), format=1)
