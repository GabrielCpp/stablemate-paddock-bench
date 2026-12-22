from ostler.servicebook import Journey, step
from services.expense_split.api.expenses import CreateExpense
from services.expense_split.api.groups import CreateGroup, GetGroup
from services.expense_split.api.members import AddMember, ListMembers
from services.expense_split.api.proving.fixtures import new_group, new_member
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
