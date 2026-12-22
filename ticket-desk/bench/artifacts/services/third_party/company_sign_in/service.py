from ostler.servicebook import Entry, Service

service = Service(
    "company_sign_in", about="Says who an employee is, for every program of the company.",
    documentation=("https://openid.net/specs/openid-connect-core-1_0.html",),
    entries=(Entry("api", "http", address="sign-in"),), format=1)
