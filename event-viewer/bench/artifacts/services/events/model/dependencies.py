"""What the event viewer depends on outside its own code: the flag that decides whether a reader sees each event's detail,
the bus its events arrive on, and the sign-in service that vouches for every reader."""

from ostler.book.dependencies import EventStream, Flag, HttpService

SHOW_EVENT_DETAIL = Flag("show-event-detail", values=("on", "off"), settings={"api": "LD_BASE_URI", "web": "LD_BASE_URI"})
COMPANY_BUS = EventStream("company-bus", source="com.example.orders", settings={"handler": "AWS_ENDPOINT_URL"})
SIGN_IN = HttpService("sign-in", settings={"api": "AUTH0_DOMAIN"})
JWKS = "/.well-known/jwks.json"
