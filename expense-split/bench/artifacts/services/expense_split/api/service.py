from ostler.servicebook import Entry, Service

api_entry = Entry("api", "http", address="api")

service = Service(
    "api",
    about="Records who paid for what in a group of people who share costs, and tells who owes what.",
    app="api",
    entries=(api_entry,),
    format=1,
    ignore=(
        "*/doc.go",
        "api/pkg/api/*",
        "api/cmd/server/main.go",
        "api/internal/app/container.go",
        "api/internal/app/server.go",
        "api/internal/app/settings.go",
        "api/internal/io/db/mappings.go",
        "api/internal/testenv/builders/*",
    ),
)
