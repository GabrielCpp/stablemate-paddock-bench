from ostler.servicebook import Journey, restart
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup, GetGroup
from services.expense_split.api.members import AddMember, ListMembers
from services.expense_split.api.proving.fixtures import new_group, new_member
from services.expense_split.api.service import api_entry
from services.expense_split.api.settlement import GetSettlement, NobodySettled
from services.expense_split.api.shared.problems import NotFound, Refused
from services.expense_split.shared.actors import friend

NOBODY = "00000000-0000-0000-0000-000000000000"
LARGEST = 9223372036854775807


def balances(answer):
    """Every balance of a settlement, so a member left out or told twice shows."""
    return sorted((each.memberId, each.amountCents) for each in answer.items)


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
    """Nobody reads, joins, spends or settles for a group that does not exist."""

    def steps(self):
        ana = yield new_member()
        yield GetGroup.by(friend, id=NOBODY, expect=NotFound)
        yield ListMembers.by(friend, groupId=NOBODY, expect=NotFound)
        yield AddMember.by(friend, groupId=NOBODY, name="Ben", expect=NotFound)
        told = yield CreateExpense.by(
            friend, groupId=NOBODY, payerId=ana.id, amountCents=100, description="Fuel", expect=NotFound
        )
        assert told.detail == "group not found"
        unsettled = yield GetSettlement.by(friend, groupId=NOBODY, expect=NotFound)
        assert unsettled.detail == "group not found"
        yield GetSettlement.by(friend, groupId=ana.id, expect=NotFound)
        blank = yield GetSettlement.by(friend, groupId="   ", expect=NotFound)
        assert blank.detail == "group not found"


class AGroupWithNobodyOrNothingToSplitIsEven(Journey):
    """A group with no member has no balance, and every member is at zero while there is nothing to owe."""

    def steps(self):
        group = yield new_group()
        assert (yield GetSettlement.by(friend, groupId=group.id, expect=NobodySettled)).items == []
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        assert balances((yield GetSettlement.by(friend, groupId=group.id))) == [(ana.id, 0)]
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=4200, description="Groceries")
        assert balances((yield GetSettlement.by(friend, groupId=group.id))) == [(ana.id, 0)]
        other = yield new_group()
        ben = yield AddMember.by(friend, groupId=other.id, name="Ben")
        assert balances((yield GetSettlement.by(friend, groupId=other.id))) == [(ben.id, 0)]
        cleo = yield AddMember.by(friend, groupId=other.id, name="Cleo")
        assert balances((yield GetSettlement.by(friend, groupId=other.id))) == sorted([(ben.id, 0), (cleo.id, 0)])
        unjoined = yield new_group()
        yield restart(api_entry)
        assert (yield GetSettlement.by(friend, groupId=unjoined.id, expect=NobodySettled)).items == []
        assert balances((yield GetSettlement.by(friend, groupId=other.id))) == sorted([(ben.id, 0), (cleo.id, 0)])
        yield GetSettlement.by(friend, groupId=NOBODY, expect=NotFound)


class AnIdNoGroupCouldHaveIsStillNoGroup(Journey):
    """An id that looks like none the product makes is told as no group, like any other id without one."""

    estimate_s = 10

    def steps(self):
        underscored = yield GetSettlement.by(friend, groupId="__x__", expect=NotFound)
        assert underscored.detail == "group not found"
        slashed = yield GetSettlement.by(friend, groupId="a/b", expect=NotFound)
        assert slashed.detail == "group not found"


class ASpareCentGoesToThePayerFirstThenDownTheMemberList(Journey):
    """The cents an amount leaves over go one to a share, the payer's first and then the others' in the order the group lists its members."""

    def steps(self):
        # A payer listed last shows a spare cent that skips the payer. A payer in the middle shows the others
        # taken from the top of the list and not from below the payer. A payer listed first shows the next cent
        # going to the second member.
        for size, amount, place_of_payer in ((3, 100, 2), (3, 1, 2), (3, 200, 0), (3, 200, 1), (7, 74, 6), (7, 74, 3)):
            group = yield new_group()
            for number in range(size):
                yield AddMember.by(friend, groupId=group.id, name=f"Friend {number}")
            listed = [each.id for each in (yield ListMembers.by(friend, groupId=group.id)).items]
            payer = listed[place_of_payer]
            others = [each for each in listed if each != payer]
            yield CreateExpense.by(friend, groupId=group.id, payerId=payer, amountCents=amount, description="Fuel")
            share, spare = divmod(amount, size)
            owed = {payer: amount - share - (1 if spare else 0)}
            for place, member in enumerate(others):
                owed[member] = -(share + (1 if place < spare - 1 else 0))
            assert balances((yield GetSettlement.by(friend, groupId=group.id))) == sorted(owed.items())


class ABalanceAddsUpEveryExpenseSplitOnItsOwn(Journey):
    """A member's balance is what they paid less their share of every expense, each expense rounded by itself."""

    def steps(self):
        group = yield new_group()
        for name in ("Ana", "Ben", "Chloe"):
            yield AddMember.by(friend, groupId=group.id, name=name)
        first, second, payer = [each.id for each in (yield ListMembers.by(friend, groupId=group.id)).items]
        for _ in range(2):
            yield CreateExpense.by(friend, groupId=group.id, payerId=payer, amountCents=100, description="Coffee")
        assert balances((yield GetSettlement.by(friend, groupId=group.id))) == sorted(
            [(payer, 132), (first, -66), (second, -66)]
        )
        yield CreateExpense.by(friend, groupId=group.id, payerId=first, amountCents=9000, description="Dinner")
        assert balances((yield GetSettlement.by(friend, groupId=group.id))) == sorted(
            [(payer, -2868), (first, 5934), (second, -3066)]
        )
        yield restart(api_entry)
        assert balances((yield GetSettlement.by(friend, groupId=group.id))) == sorted(
            [(payer, -2868), (first, 5934), (second, -3066)]
        )


class OnlyTheExpensesAGroupKeptAreSettled(Journey):
    """A balance counts no expense of another group and none that was refused."""

    def steps(self):
        ana = yield new_member()
        ben = yield AddMember.by(friend, groupId=ana.groupId, name="Ben")
        cleo = yield new_member(name="Cleo")
        dan = yield AddMember.by(friend, groupId=cleo.groupId, name="Dan")
        empty = yield new_group()
        yield CreateExpense.by(
            friend, groupId=empty.id, payerId=ana.id, amountCents=100, description="Fuel", expect=NotFound
        )
        assert (yield GetSettlement.by(friend, groupId=empty.id, expect=NobodySettled)).items == []
        yield CreateExpense.by(
            friend, groupId=ana.groupId, payerId=cleo.id, amountCents=100, description="Fuel", expect=NotFound
        )
        assert balances((yield GetSettlement.by(friend, groupId=ana.groupId))) == sorted([(ana.id, 0), (ben.id, 0)])
        yield CreateExpense.by(friend, groupId=ana.groupId, payerId=ana.id, amountCents=4200, description="Groceries")
        assert balances((yield GetSettlement.by(friend, groupId=cleo.groupId))) == sorted([(cleo.id, 0), (dan.id, 0)])
        yield CreateExpense.by(
            friend, groupId=ana.groupId, payerId=cleo.id, amountCents=100, description="Fuel", expect=NotFound
        )
        yield CreateExpense.by(
            friend, groupId=ana.groupId, payerId=ben.id, amountCents=100, description="   ", expect=Refused
        )
        assert balances((yield GetSettlement.by(friend, groupId=ana.groupId))) == sorted(
            [(ana.id, 2100), (ben.id, -2100)]
        )


class TheLargestAmountIsSplitToTheCent(Journey):
    """An amount as large as the contract takes is split in whole cents, with none rounded away."""

    def steps(self):
        group = yield new_group()
        for name in ("Ana", "Ben", "Chloe"):
            yield AddMember.by(friend, groupId=group.id, name=name)
        first, second, payer = [each.id for each in (yield ListMembers.by(friend, groupId=group.id)).items]
        yield CreateExpense.by(friend, groupId=group.id, payerId=payer, amountCents=LARGEST, description="Island")
        assert balances((yield GetSettlement.by(friend, groupId=group.id))) == sorted(
            [(payer, 6148914691236517204), (first, -3074457345618258602), (second, -3074457345618258602)]
        )
