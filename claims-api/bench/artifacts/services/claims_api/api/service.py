from ostler.servicebook import Entry, Service

api_entry = Entry("api", "http", address="api")

service = Service(
    "api",
    format=1,
    about="The claims desk API, where a policy holder files a claim and an adjuster decides it.",
    app="app/api",
    entries=(api_entry,),
    ignore=("app/api/gen/*",),
)
