from ostler.servicebook import Entry, Service

auth_entry = Entry("auth", "http", address="auth")
lapsed_entry = Entry("lapsed", "http", address="lapsed")

service = Service(
    "firebase_auth",
    format=1,
    about="Google's identity provider, which signs a person in and answers the bearer token the claims desk reads.",
    documentation=("https://firebase.google.com/docs/reference/rest/auth",),
    entries=(auth_entry, lapsed_entry),
)
