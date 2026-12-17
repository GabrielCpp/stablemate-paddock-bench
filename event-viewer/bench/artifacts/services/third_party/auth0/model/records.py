from ostler.book import Field, Opaque, Record

class User(Record):
    """A person who can sign in."""
    user_id = Opaque()
    email = Field(str)
    password = Field(str, least=8)
    read_by = "FindUser"
    unique = ("user_id", "email")
