from ostler.servicebook import Field, Record


class Balance(Record):
    """What one member is owed, or owes when the amount is below zero."""

    unique = ("memberId",)

    memberId = Field(str, least=1, example="a member's id")
    amountCents = Field(int, example=-3000)
