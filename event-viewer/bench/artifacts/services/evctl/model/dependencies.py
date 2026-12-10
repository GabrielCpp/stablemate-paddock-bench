"""What evctl depends on outside its own code: the events API it reads through, and the bus it puts orders on."""

from ostler.book.dependencies import EventStream, HttpService

EVENTS_API = HttpService("events-api", settings={"evctl": "EVCTL_API_URL"}, book="services.events")
COMPANY_BUS = EventStream("company-bus", source="com.example.orders", settings={"evctl": "AWS_ENDPOINT_URL"})
