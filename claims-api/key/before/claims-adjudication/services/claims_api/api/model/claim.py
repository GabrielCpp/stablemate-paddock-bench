from enum import StrEnum

from ostler.servicebook import Field, Opaque, Record, State
from services.claims_api.api.ledger import LedgerFile


class Claim(Record):
    """One claim a policy holder filed with the desk."""

    id = Opaque(str, why="the desk numbers claims from cl-1001 as it files them")
    policy_number = Field(str, least=1, example="POL-100", code="app/api/store.go::Claim")
    holder_uid = Opaque(str, why="the identity provider names the person who filed the claim")
    incident_date = Field(str, least=1, example="2026-03-16", code="app/api/store.go::Claim")
    amount_cents = Field(int, least=1, example=125000, code="app/api/store.go::Claim")
    description = Field(str, least=1, example="Water damage in the kitchen.", code="app/api/store.go::Claim")
    status = Field(str, one_of=("Submitted", "Approved", "Denied"), code="app/api/store.go::Claim")
    version = Field(int, least=1, code="app/api/store.go::Claim")
    unique = (("id",),)
    source = "app/api/store.go::Claim"


class StoredClaims(State[Claim, LedgerFile]):
    """The claims the desk has on file."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"

    source = "app/api/store.go::Ledger"
