from ostler.servicebook import Entry, Service

ui_entry = Entry("ui", "page", address="web")
web_api_entry = Entry("api", "http", address="web")
cli_entry = Entry("cli", "command", address="web")

service = Service("web", about="Shows the newest events of the company to a signed-in reader.", app="web",
                  entries=(ui_entry, web_api_entry, cli_entry), ignore=("web/src/routes/+layout.js",), format=1)
