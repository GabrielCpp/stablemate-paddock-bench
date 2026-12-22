from enum import StrEnum

from ostler.servicebook import Field, Opaque, Record, Resource, State


class LedgerFile(Resource):
    """The file on the service's disk that holds every claim."""

    kind = "file"
    source = "app/api/store.go::Store"


class Claim(Record):
    """One claim a holder filed against their policy."""

    id = Opaque(str, why="the desk numbers claims in the order they arrive")
    policy_number = Field(str, least=1, example="POL-1")
    holder_uid = Opaque(str, why="the sign-in service names the person")
    incident_date = Field(str, least=1, example="2026-03-14")
    amount_cents = Field(int, least=1)
    description = Field(str, least=1, example="Hail broke a skylight.")
    status = Field(str, one_of=("Submitted", "Approved", "Denied"))
    version = Field(int, least=1)
    decision_note = Field(str, required=False)


class Claims(State[Claim, LedgerFile]):
    """Every claim on the books."""

    class Value(StrEnum):
        ABSENT = "absent"
        SUBMITTED = "submitted"
        DECIDED = "decided"

    starts = Value.ABSENT
