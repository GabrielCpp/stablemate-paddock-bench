from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, Field, From, Gives, Listed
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


class BalancesWorkedOut(Gives):
    """What each member is owed or owes. The amounts add up to zero."""

    empty: bool = False
    even: bool = False


type SettleGroupResult = NoSuchGroup | StoreFailed | BalancesWorkedOut


class SettleGroup(Action):
    """Splits every expense of a group between all its members."""

    group: FindGroupResult = From(FindGroup)
    paid: Expenses.Value = From(Expenses, code="api/internal/io/db/expense_repository.go::ExpenseRepository.ListByGroup")
    kept: Members.Value = From(
        Members,
        code=(
            "api/internal/io/db/member_repository.go::MemberRepository.ListByGroup",
            "api/internal/core/services/settlement/split.go::split",
        ),
    )
    source = "api/internal/core/services/settlement/service.go::Service.Settle"

    def result(self) -> SettleGroupResult:
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                return BalancesWorkedOut(
                    empty=self.kept == Members.Value.ABSENT,
                    even=self.paid == Expenses.Value.ABSENT,
                )
            case _:
                assert_never(self.group)


class BalanceList(Answer, code=200, shape=Listed(Balance)):
    pass


class GetSettlement(Endpoint):
    """Says what each member of a group owes or is owed."""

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
            case StoreFailed():
                return Failed()
            case BalancesWorkedOut():
                return BalanceList()
            case _:
                assert_never(self.settled)
