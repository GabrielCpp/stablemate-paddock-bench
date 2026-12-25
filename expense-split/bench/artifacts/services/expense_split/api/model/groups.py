from enum import StrEnum

from ostler.servicebook import Field, Opaque, Record, Resource, State, Unseen


class GroupsCollection(Resource):
    """The Firestore collection that holds every group."""

    kind = "table"
    source = "api/internal/io/db/group_repository.go::NewGroupRepository"


class MembersCollection(Resource):
    """The Firestore collection that holds the members of every group."""

    kind = "table"
    source = "api/internal/io/db/member_repository.go::MemberRepository"


class ExpensesCollection(Resource):
    """The Firestore collection that holds the expenses of every group."""

    kind = "table"
    source = "api/internal/io/db/expense_repository.go::ExpenseRepository"


class Group(Record):
    """Some people who share costs."""

    id = Opaque(str, why="the service makes one for each group")
    name = Field(str, least=1, example="Lake house")
    createdAt = Opaque(str, why="the clock says when")
    updatedAt = Opaque(str, why="the clock says when")


class Member(Record):
    """One person of a group."""

    id = Opaque(str, why="the service makes one for each member")
    groupId = Opaque(str, why="the group's own id")
    name = Field(str, least=1, example="Ana")
    createdAt = Opaque(str, why="the clock says when")
    updatedAt = Opaque(str, why="the clock says when")


class Expense(Record):
    """An amount one member paid for the group."""

    id = Opaque(str, why="the service makes one for each expense")
    groupId = Opaque(str, why="the group's own id")
    payerId = Field(str, least=1, example="a member's id")
    amountCents = Field(int, least=1)
    description = Field(str, least=1, example="Groceries")
    createdAt = Opaque(str, why="the clock says when")
    updatedAt = Opaque(str, why="the clock says when")


unread_expenses = Unseen(
    Expense, kind="runtime", why="A settlement shows what the expenses come to. No call reads one expense back yet."
)


class Balance(Record):
    """What one member is owed by the group, or owes it. The amount has no largest value."""

    unique = ("memberId",)

    groupId = Opaque(str, why="the group's own id")
    memberId = Opaque(str, why="the member's own id")
    amountCents = Field(int, example=-3000)


class Groups(State[Group, GroupsCollection]):
    """Every group anybody made."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"

    starts = Value.ABSENT


class Members(State[Member, MembersCollection]):
    """The members of each group."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"

    starts = Value.ABSENT


class Expenses(State[Expense, ExpensesCollection]):
    """The expenses of each group."""

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"

    starts = Value.ABSENT
