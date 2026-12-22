from ostler.servicebook import Entry, Service

rpc_entry = Entry("rpc", "grpc", address="ticket")
clock_entry = Entry("clock", "clock", address="ticket")

service = Service("ticket", about="Keeps the tickets people open with IT.", app="ticket", entries=(rpc_entry, clock_entry), format=1,
                  ignore=("ticket/app/*.go",))
