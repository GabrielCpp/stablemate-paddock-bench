from ostler.servicebook import Journey
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup, GetGroup
from services.expense_split.api.members import AddMember, ListMembers
from services.expense_split.api.proving.fixtures import new_group, new_member
from services.expense_split.api.settlement import GetSettlement
from services.expense_split.api.shared.problems import Failed, NotFound
from services.expense_split.shared.actors import friend

NOBODY = "00000000-0000-0000-0000-000000000000"
MOST_CENTS = 2**63 - 1


class FriendsRecordWhatOneOfThemPaid(Journey):
    """Two friends make a group, join it, and record what one of them paid."""

    def steps(self):
        group = yield CreateGroup.by(friend, name="Lake house")
        assert (yield GetGroup.by(friend, id=group.id)).name == "Lake house"
        ana = yield AddMember.by(friend, groupId=group.id, name="  Ana ")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        assert {(one.id, one.name) for one in (yield ListMembers.by(friend, groupId=group.id)).items} == {
            (ana.id, "Ana"),
            (ben.id, "Ben"),
        }
        paid = yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=4200, description="Groceries")
        assert (paid.groupId, paid.payerId, paid.amountCents, paid.description) == (group.id, ana.id, 4200, "Groceries")


class AGroupKeepsItsMembersApart(Journey):
    """A member of one group is not listed in another, and cannot pay for it."""

    def steps(self):
        outsider = yield new_member(name="Cleo")
        group = yield new_group()
        assert (yield ListMembers.by(friend, groupId=group.id)).items == []
        refused = yield CreateExpense.by(
            friend, groupId=group.id, payerId=outsider.id, amountCents=100, description="Fuel", expect=NotFound
        )
        assert refused.detail == "payer not found"


class AnUnknownGroupTakesNothing(Journey):
    """Nobody reads, joins or spends for a group that does not exist."""

    def steps(self):
        ana = yield new_member()
        yield GetGroup.by(friend, id=NOBODY, expect=NotFound)
        yield ListMembers.by(friend, groupId=NOBODY, expect=NotFound)
        yield AddMember.by(friend, groupId=NOBODY, name="Ben", expect=NotFound)
        told = yield CreateExpense.by(
            friend, groupId=NOBODY, payerId=ana.id, amountCents=100, description="Fuel", expect=NotFound
        )
        assert told.detail == "group not found"


class ATotalTooLargeGivesNoBalance(Journey):
    """A group whose expenses pass what a 64-bit number holds is told no balance, not a wrong one."""

    def steps(self):
        ana = yield new_member()
        ben = yield AddMember.by(friend, groupId=ana.groupId, name="Ben")
        yield CreateExpense.by(friend, groupId=ana.groupId, payerId=ana.id, amountCents=MOST_CENTS, description="House")
        settled = yield GetSettlement.by(friend, groupId=ana.groupId)
        assert [(one.memberId, one.amountCents) for one in settled.items] == [
            (ana.id, MOST_CENTS // 2),
            (ben.id, -(MOST_CENTS // 2)),
        ]
        yield CreateExpense.by(friend, groupId=ana.groupId, payerId=ana.id, amountCents=1, description="Gum")
        yield GetSettlement.by(friend, groupId=ana.groupId, expect=Failed)
