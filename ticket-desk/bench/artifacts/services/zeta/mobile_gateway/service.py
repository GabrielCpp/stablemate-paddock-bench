from ostler.servicebook import Entry, Service

api_entry = Entry("api", "http", address="mobile-gateway")

service = Service("mobile_gateway", about="Gives the phone app what each of its screens shows.", app="mobile-gateway",
                  entries=(api_entry,), format=1,
                  ignore=("mobile-gateway/app/*.go", "mobile-gateway/server/server.go"))
