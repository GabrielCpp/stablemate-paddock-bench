from typing import Literal, assert_never

from ostler.servicebook import Action, Answer, Carries, Condition, Endpoint, Field, From, Gives, Validate, Writes
from services.expense_split.api.groups import FindGroup, FindGroupResult, GroupFound
from services.expense_split.api.model.groups import (
    Expense,
    Expenses,
    ExpensesCollection,
    GroupsCollection,
    Members,
    MembersCollection,
)
from services.expense_split.api.shared.problems import (
    Failed,
    Malformed,
    NoSuchGroup,
    NotFound,
    NotJson,
    Refused,
    StoreFailed,
)
from services.expense_split.shared.actors import friend

CREATE = "api/internal/core/services/expense/service.go::Service.Create"


class NoAmount(Gives):
    """The amount is not a positive number of cents."""


class NoPayer(Gives):
    """The expense names nobody who paid."""


class NoDescription(Gives):
    """The expense does not say what it was for."""


class PayerNotInGroup(Gives):
    """Nobody in the group has the payer's id."""


class ExpenseKept(Gives):
    """The expense is on the group's books."""


type RecordExpenseResult = (
    NotJson | NoAmount | NoPayer | NoDescription | NoSuchGroup | PayerNotInGroup | StoreFailed | ExpenseKept
)


class RecordExpense(Action):
    """Records what one member paid for the group."""

    checked = Validate(
        {"amountCents": Expense.amountCents, "payerId": Expense.payerId, "description": Expense.description},
        refused=NoAmount(),
        by_field={"payerId": NoPayer(), "description": NoDescription()},
        by_kind={"type": NotJson()},
        code="api/internal/core/services/expense/service.go::invalidExpenseFields",
    )
    wording: Literal["in words", "only spaces"] = Condition(
        {"in words": Expense.description, "only spaces": Carries(description="   ")},
        code="api/internal/core/services/expense/service.go::invalidExpenseFields",
    )
    group: FindGroupResult = From(FindGroup)
    payer: Literal["in the group", "not in the group"] = Condition(
        {"in the group": Members, "not in the group": Members},
        code="api/internal/core/services/member/service.go::Service.IsMember",
    )
    source = CREATE

    def result(self) -> RecordExpenseResult | tuple[ExpenseKept, Writes]:
        if self.wording == "only spaces":
            return NoDescription()
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                pass
            case _:
                assert_never(self.group)
        if self.payer == "not in the group":
            return PayerNotInGroup()
        return ExpenseKept(), Writes(Expenses, Expenses.Value.KEPT)


class ExpenseReply(Answer, code=201, shape=Expense):
    pass


class CreateExpense(Endpoint):
    """Records an expense of a group."""

    route = "POST /groups/{groupId}/expenses"
    by = friend
    takes = {
        "groupId": Field(str),
        "payerId": Expense.payerId,
        "amountCents": Expense.amountCents,
        "description": Expense.description,
    }
    needs = ((GroupsCollection, "read"), (MembersCollection, "read"), (ExpensesCollection, "write"))
    recorded: RecordExpenseResult = From(RecordExpense)
    source = "api/internal/app/controllers/expenses.go::ExpensesController.CreateExpense"

    def result(self) -> ExpenseReply | Malformed | Refused | NotFound | Failed:
        match self.recorded:
            case NotJson():
                return Malformed()
            case NoAmount():
                return Refused(detail='invalid expense: {"amountCents":"must be a positive integer"}')
            case NoPayer():
                return Refused(detail='invalid expense: {"payerId":"must not be empty"}')
            case NoDescription():
                return Refused(detail='invalid expense: {"description":"must not be empty or whitespace-only"}')
            case NoSuchGroup():
                return NotFound()
            case PayerNotInGroup():
                return NotFound(detail="payer not found")
            case StoreFailed():
                return Failed()
            case ExpenseKept():
                return ExpenseReply()
            case _:
                assert_never(self.recorded)
