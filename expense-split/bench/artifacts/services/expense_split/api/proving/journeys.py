from ostler.servicebook import Journey
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup, GetGroup
from services.expense_split.api.members import AddMember, ListMembers
from services.expense_split.api.proving.fixtures import join, new_group, new_member
from services.expense_split.api.settlement import GetSettlement
from services.expense_split.api.shared.problems import NotFound
from services.expense_split.shared.actors import friend

NOBODY = "00000000-0000-0000-0000-000000000000"
LARGEST = 9_223_372_036_854_775_807
MISTYPED = ("lake-house", "lake/house", "..", "__lake__")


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
    """Nobody reads, joins, settles or spends for a group that does not exist."""

    def steps(self):
        ana = yield new_member()
        yield GetGroup.by(friend, id=NOBODY, expect=NotFound)
        yield ListMembers.by(friend, groupId=NOBODY, expect=NotFound)
        unsettled = yield GetSettlement.by(friend, groupId=NOBODY, expect=NotFound)
        assert unsettled.detail == "group not found"
        yield AddMember.by(friend, groupId=NOBODY, name="Ben", expect=NotFound)
        told = yield CreateExpense.by(
            friend, groupId=NOBODY, payerId=ana.id, amountCents=100, description="Fuel", expect=NotFound
        )
        assert told.detail == "group not found"


class EveryMemberGetsASignedBalance(Journey):
    """Three friends read who is owed and who owes, and the amounts of the group add up to zero."""

    estimate_s = 5

    def steps(self):
        group = yield new_group()
        ana, ben, chloe = yield from join(group, "Ana", "Ben", "Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=9000, description="Dinner")
        first = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in first] == [(ana.id, 6000), (ben.id, -3000), (chloe.id, -3000)]
        assert {one.groupId for one in first} == {group.id}
        yield CreateExpense.by(friend, groupId=group.id, payerId=ben.id, amountCents=6001, description="Car")
        second = (yield GetSettlement.by(friend, groupId=group.id)).items
        assert [(one.memberId, one.amountCents) for one in second] == [(ana.id, 4000), (ben.id, 1000), (chloe.id, -5000)]
        assert sum(one.amountCents for one in second) == 0


class OneHundredCentsBetweenThree(Journey):
    """The cent that 100 cents leave between three members is the payer's."""

    estimate_s = 5

    def steps(self):
        group = yield new_group()
        ana, ben, chloe = yield from join(group, "Ana", "Ben", "Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=100, description="Coffee")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [(one.memberId, one.amountCents) for one in settled.items] == [(ana.id, 66), (ben.id, -33), (chloe.id, -33)]


class LeftoverCentsFollowTheOrderOfTheMembers(Journey):
    """The payer takes the first leftover cent, and the others take theirs in the order the group lists its members."""

    estimate_s = 5

    def steps(self):
        group = yield new_group()
        ana, ben, chloe, dan, eve = yield from join(group, "Ana", "Ben", "Chloe", "Dan", "Eve")
        joined = [ana.id, ben.id, chloe.id, dan.id, eve.id]
        assert [one.id for one in (yield ListMembers.by(friend, groupId=group.id)).items] == joined
        yield CreateExpense.by(friend, groupId=group.id, payerId=chloe.id, amountCents=103, description="Coffee")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [one.memberId for one in settled.items] == joined
        assert [one.amountCents for one in settled.items] == [-21, -21, 82, -20, -20]


class OneCentStaysWithItsPayer(Journey):
    """The smallest expense leaves everybody even, because its only cent is the payer's own share."""

    estimate_s = 5

    def steps(self):
        group = yield new_group()
        _, ben, _ = yield from join(group, "Ana", "Ben", "Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ben.id, amountCents=1, description="Sweet")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [one.amountCents for one in settled.items] == [0, 0, 0]


class EveryCentCountsHoweverMuchIsSpent(Journey):
    """The balances stay exact and add up to zero when the group spends more than the largest expense."""

    estimate_s = 5

    def steps(self):
        group = yield new_group()
        ana, ben, chloe = yield from join(group, "Ana", "Ben", "Chloe")
        for island in ("First island", "Second island"):
            yield CreateExpense.by(
                friend, groupId=group.id, payerId=ana.id, amountCents=LARGEST, description=island
            )
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [(one.memberId, one.amountCents) for one in settled.items] == [
            (ana.id, 12297829382473034408),
            (ben.id, -6148914691236517204),
            (chloe.id, -6148914691236517204),
        ]


class AGroupWithNoExpenseIsEven(Journey):
    """Every member of a group with no expense has a balance of zero, whatever another group spent."""

    estimate_s = 5

    def steps(self):
        elsewhere = yield new_member(name="Dan")
        yield CreateExpense.by(
            friend, groupId=elsewhere.groupId, payerId=elsewhere.id, amountCents=5000, description="Taxi"
        )
        group = yield new_group()
        ana, ben = yield from join(group, "Ana", "Ben")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [(one.memberId, one.amountCents) for one in settled.items] == [(ana.id, 0), (ben.id, 0)]


class AGroupWithNoMemberHasNoBalance(Journey):
    """The settlement of a group nobody joined is an empty list."""

    estimate_s = 3

    def steps(self):
        group = yield new_group()
        assert (yield GetSettlement.by(friend, groupId=group.id)).items == []


class AMistypedIdFindsNothing(Journey):
    """An id the service never makes finds no group and no payer, whatever is written in it."""

    estimate_s = 5

    def steps(self):
        ana = yield new_member()
        yield GetSettlement.by(friend, groupId=" ", expect=NotFound)
        for typo in MISTYPED:
            yield GetSettlement.by(friend, groupId=typo, expect=NotFound)
            yield GetGroup.by(friend, id=typo, expect=NotFound)
            yield ListMembers.by(friend, groupId=typo, expect=NotFound)
        told = yield CreateExpense.by(
            friend, groupId=ana.groupId, payerId="lake/house", amountCents=100, description="Fuel", expect=NotFound
        )
        assert told.detail == "payer not found"
