from ostler.servicebook import Entry, Service

cli_entry = Entry("cli", "command", address="mapgen")
work_entry = Entry("work", "files", address="work")

service = Service(
    "mapgen",
    about="Draws a random adventure map as a picture, and draws the same one again from its seed.",
    app="mapgen",
    entries=(cli_entry, work_entry),
    ignore=("tests/*", "**/__init__.py"),
    format=1,
)
