from ostler.servicebook import Entry, Service

api_entry = Entry("api", "http", address="api")

service = Service(
    "claims",
    about="Takes insurance claims from their holders and records what an adjuster decides.",
    app="app/api",
    entries=(api_entry,),
    format=1,
    ignore=("app/api/gen/*", "app/api/go.mod", "app/api/go.sum", "app/api/Makefile", "app/api/openapi.yml", "app/api/main.go"),
)
