from ostler.servicebook import Entry, Service

phone_entry = Entry("phone", "mobile", address="phone")

service = Service(
    "phone", about="The app an employee asks IT for help with.", app=".", entries=(phone_entry,), format=1,
    ignore=("lib/api/mobilegateway/v1/mobilegateway.pbjson.dart", "lib/core/config/app_router.g.dart",
            "lib/core/config/context_extensions.dart", "lib/core/config/provider_retry.dart", "lib/core/theme/*",
            "lib/main.dart", "lib/app.dart"))
