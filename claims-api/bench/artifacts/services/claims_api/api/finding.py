from __future__ import annotations

from typing import assert_never

from ostler.servicebook import Action, From, Gives
from services.claims_api.api.model.claim import NamedClaim, StoredClaims


class NotOnFile(Gives):
    pass


class OnFile(Gives):
    noted: bool


class FindClaim(Action):
    """Looks a claim up by its number, and says whether it carries a decision note."""

    type Outcome = NotOnFile | OnFile
    stored: StoredClaims.Value = From(StoredClaims, code="app/api/store.go::Read")
    entry: NamedClaim.Value = From(NamedClaim, code=("app/api/get.go::GetClaim", "app/api/decide.go::DecideClaim"))
    source = "app/api/store.go::FindClaim"

    def result(self) -> FindClaim.Outcome:
        if self.stored == StoredClaims.Value.ABSENT:
            return NotOnFile()
        match self.entry:
            case NamedClaim.Value.NONE:
                return NotOnFile()
            case NamedClaim.Value.ON_FILE | NamedClaim.Value.NOTED:
                return OnFile(noted=self.entry == NamedClaim.Value.NOTED)
            case _:
                assert_never(self.entry)
