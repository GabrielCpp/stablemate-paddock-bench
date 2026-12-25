from ostler.servicebook import Journey
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup, GetGroup
from services.expense_split.api.members import AddMember, ListMembers
from services.expense_split.api.proving.fixtures import new_group, new_member
from services.expense_split.api.settlement import GetSettlement
from services.expense_split.api.shared.problems import NotFound
from services.expense_split.shared.actors import friend

NOBODY = "00000000-0000-0000-0000-000000000000"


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


class AnIdNoGroupCouldHaveIsNotFound(Journey):
    """An id that is reserved or holds a slash answers like any unknown group."""

    estimate_s = 2

    def steps(self):
        for odd in ("__x__", "a/b", ".."):
            told = yield GetGroup.by(friend, id=odd, expect=NotFound)
            assert told.detail == "group not found"
            told = yield GetSettlement.by(friend, groupId=odd, expect=NotFound)
            assert told.detail == "group not found"


class EachMemberReadsWhatTheyAreOwedOrOwe(Journey):
    """One member paid for three. The payer is owed the others' parts, and a second expense changes every balance."""

    estimate_s = 2

    def steps(self):
        group = yield new_group()
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        chloe = yield AddMember.by(friend, groupId=group.id, name="Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=9000, description="Dinner")
        first = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in first] == [(ana.id, 6000), (ben.id, -3000), (chloe.id, -3000)]
        assert {one.groupId for one in first} == {group.id}
        yield CreateExpense.by(friend, groupId=group.id, payerId=ben.id, amountCents=6000, description="Car")
        second = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in second] == [(ana.id, 4000), (ben.id, 1000), (chloe.id, -5000)]


class LeftoverCentsGoToThePayerFirst(Journey):
    """The payer takes the first cent left over, and the others one each in the order the group lists them."""

    estimate_s = 3

    def steps(self):
        for amount, payer_is_owed, others_owe in ((100, 66, [-33, -33]), (200, 133, [-67, -66]), (1, 0, [0, 0])):
            group = yield new_group()
            yield AddMember.by(friend, groupId=group.id, name="Ana")
            ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
            yield AddMember.by(friend, groupId=group.id, name="Chloe")
            yield CreateExpense.by(friend, groupId=group.id, payerId=ben.id, amountCents=amount, description="Coffee")
            listed = [one.id for one in (yield ListMembers.by(friend, groupId=group.id)).items]
            settled = (yield GetSettlement.by(friend, groupId=group.id)).items
            owed = {one.memberId: one.amountCents for one in settled}
            assert owed[ben.id] == payer_is_owed
            assert [owed[one] for one in listed if one != ben.id] == others_owe
            assert sum(owed.values()) == 0


class ABalancePassesTheLargestExpense(Journey):
    """Several expenses of the largest amount the service takes still settle to the cent."""

    estimate_s = 2

    def steps(self):
        group = yield new_group()
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        for description in ("Castle", "Island", "Moon"):
            yield CreateExpense.by(
                friend,
                groupId=group.id,
                payerId=ana.id,
                amountCents=9_223_372_036_854_775_807,
                description=description,
            )
        settled = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in settled] == [
            (ana.id, 13_835_058_055_282_163_709),
            (ben.id, -13_835_058_055_282_163_709),
        ]


class ALateMemberSharesEarlierExpenses(Journey):
    """Somebody who joins after an expense takes a part of it."""

    estimate_s = 2

    def steps(self):
        group = yield new_group()
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=9000, description="Dinner")
        alone = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in alone] == [(ana.id, 0)]
        dan = yield AddMember.by(friend, groupId=group.id, name="Dan")
        shared = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in shared] == [(ana.id, 4500), (dan.id, -4500)]


class NobodyOwesBeforeTheFirstExpense(Journey):
    """A group nobody joined has no balance, and members who paid nothing read zero, whatever another group spent."""

    estimate_s = 2

    def steps(self):
        group = yield new_group()
        assert (yield GetSettlement.by(friend, groupId=group.id)).items == []
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        other = yield new_member(name="Cleo")
        yield CreateExpense.by(friend, groupId=other.groupId, payerId=other.id, amountCents=100, description="Fuel")
        settled = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in settled] == [(ana.id, 0), (ben.id, 0)]


class AnUnknownGroupHasNoSettlement(Journey):
    """Nobody settles a group that does not exist, and asking makes none."""

    estimate_s = 1

    def steps(self):
        told = yield GetSettlement.by(friend, groupId=NOBODY, expect=NotFound)
        assert (told.type, told.title, told.status, told.detail) == (
            "about:blank#not-found",
            "Not Found",
            404,
            "group not found",
        )
        yield GetGroup.by(friend, id=NOBODY, expect=NotFound)
