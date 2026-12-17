from ostler.book import Entry, Service

service = Service(
    "auth0",
    about="Keeps people's accounts and proves who they are.",
    documentation=("https://auth0.com/docs",),
    entries=(Entry("api", "http", address="sign-in"), Entry("ui", "page", address="sign-in")),
)
