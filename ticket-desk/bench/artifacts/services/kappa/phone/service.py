from ostler.servicebook import Entry, Service

phone_entry = Entry("phone", "mobile", address="phone")

service = Service("phone", about="The app an employee asks IT for help with.", app=".", entries=(phone_entry,), format=1)
