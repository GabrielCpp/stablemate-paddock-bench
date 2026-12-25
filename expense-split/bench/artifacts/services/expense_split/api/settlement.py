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


class ExpensesSettled(Gives):
    """What each member is owed or owes, in the order they joined."""

    empty: bool = False
    even: bool = False


type SettleExpensesResult = NoSuchGroup | StoreFailed | ExpensesSettled


class SettleExpenses(Action):
    """Splits every expense evenly between all members, a leftover cent each to the payer first and then to the others in the order they joined."""

    group: FindGroupResult = From(FindGroup)
    spent: Expenses.Value = From(
        Expenses,
        code=(
            "api/internal/io/db/expense_repository.go::ExpenseRepository.ListByGroup",
            "api/internal/core/services/settlement/service.go::split",
        ),
    )
    sharing: Members.Value = From(Members, code="api/internal/io/db/member_repository.go::MemberRepository.ListByGroup")
    source = "api/internal/core/services/settlement/service.go::Service.Settle"

    def result(self) -> SettleExpensesResult:
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                return ExpensesSettled(
                    empty=self.sharing == Members.Value.ABSENT, even=self.spent == Expenses.Value.ABSENT
                )
            case _:
                assert_never(self.group)


class BalanceList(Answer, code=200, shape=Listed(Balance)):
    pass


class GetSettlement(Endpoint):
    """Tells what each member of a group is owed or owes, in the order they joined."""

    route = "GET /groups/{groupId}/settlement"
    by = friend
    takes = {"groupId": Field(str)}
    needs = ((GroupsCollection, "read"), (MembersCollection, "read"), (ExpensesCollection, "read"))
    settled: SettleExpensesResult = From(SettleExpenses)
    source = "api/internal/app/controllers/settlement.go::SettlementController.GetSettlement"

    def result(self) -> BalanceList | NotFound | Failed:
        match self.settled:
            case NoSuchGroup():
                return NotFound()
            case StoreFailed():
                return Failed()
            case ExpensesSettled():
                return BalanceList()
            case _:
                assert_never(self.settled)
