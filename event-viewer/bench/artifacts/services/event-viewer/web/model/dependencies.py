"""What the web service depends on outside its own code: the flag the page reads in the browser."""

from ostler.book.dependencies import Flag

SHOW_EVENT_DETAIL = Flag("show-event-detail", values=("on", "off"), settings={"web": "LD_BASE_URI"})
