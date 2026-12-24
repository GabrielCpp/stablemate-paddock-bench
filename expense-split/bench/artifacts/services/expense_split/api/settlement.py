from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Condition, Endpoint, Field, From, Gives, Listed
from services.expense_split.api.groups import FindGroup, FindGroupResult, GroupFound
from services.expense_split.api.model.groups import (
    Balance,
    Expenses,
    ExpensesCollection,
    GroupsCollection,
    Members,
    MembersCollection,
)
from services.expense_split.api.shared.problems import Failed, NoSuchGroup, NotFound, StoreFailed
from services.expense_split.shared.actors import friend


class GroupSettled(Gives):
    """Every member has a balance, and the balances add up to zero."""

    empty: bool = False
    nothing_paid: bool = False


class TotalTooLarge(Gives):
    """The expenses add up to more cents than a 64-bit number holds."""


type SettleGroupResult = NoSuchGroup | StoreFailed | TotalTooLarge | GroupSettled


class SettleGroup(Action):
    """Splits every expense of a group between all its members, each leftover cent to the payer first."""

    group: FindGroupResult = From(FindGroup)
    paid: Expenses.Value = From(Expenses, code="api/internal/io/db/expense_repository.go::ExpenseRepository.ListByGroup")
    sharing: Members.Value = From(Members, code="api/internal/io/db/member_repository.go::MemberRepository.ListByGroup")
    total: Literal["fits", "too large"] = Condition(
        {"fits": Expenses, "too large": Expenses},
        code="api/internal/core/services/settlement/split.go::split",
    )
    source = "api/internal/core/services/settlement/service.go::Service.Settle"

    def result(self) -> SettleGroupResult:
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                if self.total == "too large":
                    return TotalTooLarge()
                return GroupSettled(
                    empty=self.sharing == Members.Value.ABSENT, nothing_paid=self.paid == Expenses.Value.ABSENT
                )
            case _:
                assert_never(self.group)


class BalanceList(Answer, code=200, shape=Listed(Balance)):
    pass


class GetSettlement(Endpoint):
    """Says what each member of a group is owed or owes."""

    route = "GET /groups/{groupId}/settlement"
    by = friend
    takes = {"groupId": Field(str)}
    needs = ((GroupsCollection, "read"), (ExpensesCollection, "read"), (MembersCollection, "read"))
    settled: SettleGroupResult = From(SettleGroup)
    source = "api/internal/app/controllers/settlement.go::SettlementController.GetSettlement"

    def result(self) -> BalanceList | NotFound | Failed:
        match self.settled:
            case NoSuchGroup():
                return NotFound()
            case StoreFailed() | TotalTooLarge():
                return Failed()
            case GroupSettled():
                return BalanceList()
            case _:
                assert_never(self.settled)
