from ostler.servicebook import Journey, step
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup, GetGroup
from services.expense_split.api.members import AddMember, ListMembers
from services.expense_split.api.proving.fixtures import new_group, new_member
from services.expense_split.api.settlement import GetSettlement
from services.expense_split.api.shared.problems import NotFound
from services.expense_split.shared.actors import friend

WRONG = "00000000-0000-0000-0000-000000000000"


class ExpenseSplitU1(Journey):
    """Start a group"""

    manual = "systems/expense-split/manuals/expense-split.md#U1"
    starts_empty = True

    def steps(self):
        yield step("Send `POST /groups` with the name `Lake weekend`. The group comes back with that name and its number.")
        group = yield CreateGroup.by(friend, name="Lake weekend")
        assert group.name == "Lake weekend"
        assert group.id
        yield step("Send `POST /groups/{groupId}/members` once for Ana, once for Ben and once for Chloe. Each one comes back with their name and their own number.")
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        chloe = yield AddMember.by(friend, groupId=group.id, name="Chloe")
        assert [ana.name, ben.name, chloe.name] == ["Ana", "Ben", "Chloe"]
        assert len({ana.id, ben.id, chloe.id}) == 3
        yield step("Send `GET /groups/{groupId}/members`. The three friends are in the list, and nobody else is.")
        listed = yield ListMembers.by(friend, groupId=group.id)
        assert sorted(each.name for each in listed.items) == ["Ana", "Ben", "Chloe"]
        yield step("Result: the group has its three friends, and each of them has a number.")
        assert {each.id for each in listed.items} == {ana.id, ben.id, chloe.id}


class ExpenseSplitU3(Journey):
    """Find out who owes what"""

    manual = "systems/expense-split/manuals/expense-split.md#U3"
    starts_empty = True

    def steps(self):
        group = yield new_group(name="Lake weekend")
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        chloe = yield AddMember.by(friend, groupId=group.id, name="Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=9000, description="Dinner")
        yield step("Send `GET /groups/{groupId}/settlement`. Ana is owed 6000 cents, Ben owes 3000 and Chloe owes 3000.")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [(each.memberId, each.amountCents) for each in settled.items] == [(ana.id, 6000), (ben.id, -3000), (chloe.id, -3000)]
        yield step("Ben records the car, 6000 cents.")
        car = yield CreateExpense.by(friend, groupId=group.id, payerId=ben.id, amountCents=6000, description="Car")
        assert (car.payerId, car.amountCents) == (ben.id, 6000)
        yield step("Send `GET /groups/{groupId}/settlement` again. Ana is owed 4000 cents, Ben is owed 1000 and Chloe owes 5000.")
        again = yield GetSettlement.by(friend, groupId=group.id)
        assert [(each.memberId, each.amountCents) for each in again.items] == [(ana.id, 4000), (ben.id, 1000), (chloe.id, -5000)]
        yield step("Result: each friend reads their own balance, and what is owed adds up to what is due.")
        assert sum(each.amountCents for each in again.items) == 0


class ExpenseSplitU4(Journey):
    """Split a bill that does not divide evenly"""

    manual = "systems/expense-split/manuals/expense-split.md#U4"
    starts_empty = True

    def steps(self):
        group = yield new_group(name="Lake weekend")
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        chloe = yield AddMember.by(friend, groupId=group.id, name="Chloe")
        yield step("Ben records a coffee of 200 cents.")
        coffee = yield CreateExpense.by(friend, groupId=group.id, payerId=ben.id, amountCents=200, description="Coffee")
        assert coffee.amountCents == 200
        yield step("Send `GET /groups/{groupId}/settlement`. Ben is owed 133 cents, Ana owes 67 and Chloe owes 66.")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [(each.memberId, each.amountCents) for each in settled.items] == [(ana.id, -67), (ben.id, 133), (chloe.id, -66)]
        yield step("Result: the balances add up to zero, and no cent of the 200 went missing.")
        assert sum(each.amountCents for each in settled.items) == 0


class ExpenseSplitU6(Journey):
    """Record a bill paid by an outsider"""

    manual = "systems/expense-split/manuals/expense-split.md#U6"
    starts_empty = True

    def steps(self):
        group = yield new_group(name="Lake weekend")
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        chloe = yield AddMember.by(friend, groupId=group.id, name="Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=9000, description="Dinner")
        outsider = yield new_member(name="Ana")
        before = yield GetSettlement.by(friend, groupId=group.id)
        yield step("Send a bill to `Lake weekend` with the number Ana has in the other group. The product answers \"payer not found\".")
        refused = yield CreateExpense.by(
            friend, groupId=group.id, payerId=outsider.id, amountCents=6000, description="Car", expect=NotFound)
        assert refused.detail == "payer not found"
        yield step("Send `GET /groups/{groupId}/settlement`. The balances are as they were before.")
        after = yield GetSettlement.by(friend, groupId=group.id)
        assert [(each.memberId, each.amountCents) for each in after.items] == [(ana.id, 6000), (ben.id, -3000), (chloe.id, -3000)]
        yield step("Result: a bill counts only when a friend of this group paid it.")
        assert [(each.memberId, each.amountCents) for each in after.items] == [
            (each.memberId, each.amountCents) for each in before.items
        ]


class ExpenseSplitU7(Journey):
    """Join a group that already has bills"""

    manual = "systems/expense-split/manuals/expense-split.md#U7"
    starts_empty = True

    def steps(self):
        group = yield new_group(name="Lake weekend")
        ana = yield AddMember.by(friend, groupId=group.id, name="Ana")
        ben = yield AddMember.by(friend, groupId=group.id, name="Ben")
        chloe = yield AddMember.by(friend, groupId=group.id, name="Chloe")
        yield CreateExpense.by(friend, groupId=group.id, payerId=ana.id, amountCents=9000, description="Dinner")
        yield step("Dan joins the group.")
        dan = yield AddMember.by(friend, groupId=group.id, name="Dan")
        assert dan.name == "Dan"
        yield step("Send `GET /groups/{groupId}/settlement`. Ana is owed 6750 cents, and Ben, Chloe and Dan owe 2250 each.")
        settled = yield GetSettlement.by(friend, groupId=group.id)
        assert [(each.memberId, each.amountCents) for each in settled.items] == [(ana.id, 6750), (ben.id, -2250), (chloe.id, -2250), (dan.id, -2250)]
        yield step("Result: Dan shares the dinner that was paid before they came.")
        assert settled.items[3].memberId == dan.id


class ExpenseSplitU8(Journey):
    """Use a group number with a typing mistake"""

    manual = "systems/expense-split/manuals/expense-split.md#U8"
    starts_empty = True

    def steps(self):
        group = yield new_group()
        ben = yield new_member(name="Ben")
        yield step("Send `GET /groups/{groupId}` with the wrong number. The product answers \"group not found\".")
        lost = yield GetGroup.by(friend, id=WRONG, expect=NotFound)
        assert lost.detail == "group not found"
        yield step("Send a bill to the wrong number. The product answers \"group not found\".")
        refused = yield CreateExpense.by(
            friend, groupId=WRONG, payerId=ben.id, amountCents=6000, description="Car", expect=NotFound)
        assert refused.detail == "group not found"
        yield step("Send `GET /groups/{groupId}` with the right number. The group comes back with its name.")
        found = yield GetGroup.by(friend, id=group.id)
        assert found.name == group.name
        yield step("Result: Ben sees that the number was wrong, and no bill was kept.")
        still = yield GetGroup.by(friend, id=WRONG, expect=NotFound)
        assert still.detail == "group not found"
