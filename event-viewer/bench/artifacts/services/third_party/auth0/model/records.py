from ostler.servicebook import Field, Opaque, Record, Unseen


class User(Record):
    """A person who can sign in."""

    user_id = Opaque()
    email = Field(str)
    password = Field(str, least=8)
    unique = ("user_id", "email")


Unseen(User.password, "the vendor never gives a password back", kind="external")
