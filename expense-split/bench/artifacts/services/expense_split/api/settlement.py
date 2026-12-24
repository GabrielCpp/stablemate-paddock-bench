from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, Field, From, Gives, Impossible, Listed, Unreachable
from services.expense_split.api.members import GatherMembers, GatherMembersResult, MembersGathered
from services.expense_split.api.model.groups import (
    Expenses,
    ExpensesCollection,
    GroupsCollection,
    MembersCollection,
)
from services.expense_split.api.model.settlement import Balance
from services.expense_split.api.shared.problems import Failed, NoSuchGroup, NotFound, StoreFailed
from services.expense_split.shared.actors import friend


class NobodyToSettle(Gives):
    """The group has no member."""


class AllEven(Gives):
    """Nobody has paid anything, so every member is at zero."""


class ExpensesSplit(Gives):
    """Every expense is split between all the members, and each member has their balance."""


type SettleGroupResult = NoSuchGroup | StoreFailed | NobodyToSettle | AllEven | ExpensesSplit


class SettleGroup(Action):
    """Splits each expense of a group on its own between every member it has now, the payer first for a spare cent."""

    gathered: GatherMembersResult = From(GatherMembers)
    paid: Expenses.Value | Unreachable = From(
        Expenses, Unreachable, code="api/internal/io/db/expense_repository.go::ExpenseRepository.ListByGroup"
    )
    source = "api/internal/core/services/settlement/service.go::Service.Settle"

    def result(self) -> SettleGroupResult | Impossible:
        match self.gathered:
            case NoSuchGroup() | StoreFailed():
                return self.gathered
            case MembersGathered():
                pass
            case _:
                assert_never(self.gathered)
        match self.paid:
            case Unreachable():
                return StoreFailed()
            case Expenses.Value.ABSENT:
                return NobodyToSettle() if self.gathered.empty else AllEven()
            case Expenses.Value.KEPT:
                if self.gathered.empty:
                    return Impossible("only a member can pay, and nobody leaves a group")
                return ExpensesSplit()
            case _:
                assert_never(self.paid)


class NobodySettled(Answer, code=200, shape=Listed(Balance, most=0)):
    pass


class Settled(Answer, code=200, shape=Listed(Balance, least=1)):
    pass


class GetSettlement(Endpoint):
    """Tells what every member of a group is owed or owes."""

    route = "GET /groups/{groupId}/settlement"
    by = friend
    takes = {"groupId": Field(str)}
    needs = ((GroupsCollection, "read"), (MembersCollection, "read"), (ExpensesCollection, "read"))
    settled: SettleGroupResult = From(SettleGroup)
    source = "api/internal/app/controllers/settlement.go::SettlementController.GetSettlement"

    def result(self) -> NobodySettled | Settled | NotFound | Failed:
        match self.settled:
            case NoSuchGroup():
                return NotFound(headers={"Content-Type": "application/problem+json"})
            case StoreFailed():
                return Failed()
            case NobodyToSettle():
                return NobodySettled()
            case AllEven() | ExpensesSplit():
                return Settled()
            case _:
                assert_never(self.settled)
