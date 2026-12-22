from ostler.servicebook import Entry, Service

emulator = Entry("auth", "http", address="auth")
past = Entry("past", "http", address="past")

service = Service(
    "firebase_auth",
    about="Google's sign-in service, which issues the tokens a claim is filed under.",
    documentation=("https://firebase.google.com/docs/reference/rest/auth",),
    entries=(emulator, past),
    format=1,
)
