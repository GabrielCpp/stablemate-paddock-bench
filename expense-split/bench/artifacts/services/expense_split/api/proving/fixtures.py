from ostler.servicebook import fixture
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup
from services.expense_split.api.members import AddMember
from services.expense_split.api.model.groups import Expense, Group, Member
from services.expense_split.shared.actors import friend


@fixture(Group)
def new_group(name: str = "Lake house"):
    """A group with nobody in it."""
    return (yield CreateGroup.by(friend, name=name))


@fixture(Member)
def new_member(name: str = "Ana"):
    """The first member of a new group."""
    group = yield new_group()
    return (yield AddMember.by(friend, groupId=group.id, name=name))


def join(group: Group, *names: str):
    """The members a group gets when these people join it, one after the other."""
    members = []
    for name in names:
        members.append((yield AddMember.by(friend, groupId=group.id, name=name)))
    return members


@fixture(Expense)
def new_expense(amount: int = 4200):
    """An expense the first member of a new group paid."""
    payer = yield new_member()
    return (
        yield CreateExpense.by(friend, groupId=payer.groupId, payerId=payer.id, amountCents=amount, description="Groceries")
    )
