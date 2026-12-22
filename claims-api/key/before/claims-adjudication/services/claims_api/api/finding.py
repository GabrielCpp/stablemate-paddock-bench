from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Action, From, Gives
from services.claims_api.api.model.claim import StoredClaims


class NotOnFile(Gives):
    pass


class OnFile(Gives):
    pass


class FindClaim(Action):
    """Looks a claim up by its number."""

    type Outcome = NotOnFile | OnFile
    stored: StoredClaims.Value = From(StoredClaims, code=("app/api/store.go::Read", "app/api/get.go::GetClaim"))
    source = "app/api/store.go::FindClaim"

    def result(self) -> FindClaim.Outcome:
        match self.stored:
            case StoredClaims.Value.ABSENT:
                return NotOnFile()
            case StoredClaims.Value.KEPT:
                return OnFile()
            case _:
                assert_never(self.stored)
