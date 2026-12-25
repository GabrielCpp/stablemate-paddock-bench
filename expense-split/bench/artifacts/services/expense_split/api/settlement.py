from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, Field, From, Gives, Impossible, Listed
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
    """What each member is owed or owes. The amounts add up to zero, however large they get."""

    nobody: bool = False
    even: bool = False


type SettleGroupResult = NoSuchGroup | StoreFailed | GroupSettled


class SettleGroup(Action):
    """Splits every expense of a group between the members it has now, the payer taking the first cent left over and the others one each in the order the group lists them."""

    group: FindGroupResult = From(FindGroup)
    members: Members.Value = From(Members, code="api/internal/io/db/member_repository.go::MemberRepository.ListByGroup")
    expenses: Expenses.Value = From(
        Expenses,
        code=(
            "api/internal/io/db/expense_repository.go::ExpenseRepository.ListByGroup",
            "api/internal/core/services/settlement/service.go::split",
        ),
    )
    source = "api/internal/core/services/settlement/service.go::Service.Settle"

    def result(self) -> SettleGroupResult | Impossible:
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                pass
            case _:
                assert_never(self.group)
        nobody = self.members == Members.Value.ABSENT
        even = self.expenses == Expenses.Value.ABSENT
        if nobody and not even:
            return Impossible("only a member of the group can pay, and nobody leaves a group")
        return GroupSettled(nobody=nobody, even=even)


class Settlement(Answer, code=200, shape=Listed(Balance)):
    pass


class GetSettlement(Endpoint):
    """Says what each member of a group is owed or owes, in the order they joined."""

    route = "GET /groups/{groupId}/settlement"
    by = friend
    takes = {"groupId": Field(str)}
    needs = ((GroupsCollection, "read"), (MembersCollection, "read"), (ExpensesCollection, "read"))
    settled: SettleGroupResult = From(SettleGroup)
    source = "api/internal/app/controllers/settlements.go::SettlementsController.GetSettlement"

    def result(self) -> Settlement | NotFound | Failed:
        match self.settled:
            case NoSuchGroup():
                return NotFound()
            case StoreFailed():
                return Failed()
            case GroupSettled():
                return Settlement()
            case _:
                assert_never(self.settled)
