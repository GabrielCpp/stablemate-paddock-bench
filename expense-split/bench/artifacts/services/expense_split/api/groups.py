from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, Field, From, Gives, Unreachable, Validate, Writes
from services.expense_split.api.model.groups import Group, Groups, GroupsCollection
from services.expense_split.api.shared.problems import (
    Failed,
    Malformed,
    NoName,
    NoSuchGroup,
    NotFound,
    NotJson,
    Refused,
    StoreFailed,
)
from services.expense_split.shared.actors import friend


class GroupMade(Gives):
    """The group exists."""


type MakeGroupResult = NotJson | NoName | StoreFailed | GroupMade


class MakeGroup(Action):
    """Makes a group with a name."""

    checked = Validate(
        {"name": Group.name},
        refused=NoName(),
        by_kind={"type": NotJson()},
        code="api/internal/core/services/group/service.go::Service.Create",
    )
    kept: Groups.Value | Unreachable = From(Groups, Unreachable, code="api/internal/io/db/repository.go::Repository.Set")
    source = "api/internal/core/services/group/service.go::Service.Create"

    def result(self) -> MakeGroupResult | tuple[GroupMade, Writes]:
        match self.kept:
            case Unreachable():
                return StoreFailed()
            case Groups.Value.ABSENT | Groups.Value.KEPT:
                return GroupMade(), Writes(Groups, Groups.Value.KEPT)
            case _:
                assert_never(self.kept)


class GroupReply(Answer, code=201, shape=Group):
    pass


class CreateGroup(Endpoint):
    """Makes a group."""

    route = "POST /groups"
    by = friend
    takes = {"name": Group.name}
    needs = ((GroupsCollection, "read", "write"),)
    made: MakeGroupResult = From(MakeGroup)
    source = "api/internal/app/controllers/groups.go::GroupsController.CreateGroup"

    def result(self) -> GroupReply | Malformed | Refused | Failed:
        match self.made:
            case NotJson():
                return Malformed()
            case NoName():
                return Refused(detail='invalid group name: {"name":"must not be empty or whitespace-only"}')
            case StoreFailed():
                return Failed()
            case GroupMade():
                return GroupReply()
            case _:
                assert_never(self.made)


class GroupFound(Gives):
    """The group with this id."""


type FindGroupResult = NoSuchGroup | StoreFailed | GroupFound


class FindGroup(Action):
    """Finds one group by its id, and none by an id of a form the service never makes."""

    kept: Groups.Value | Unreachable = From(Groups, Unreachable, code="api/internal/io/db/repository.go::Repository.Get")
    source = "api/internal/core/services/group/service.go::Service.Get"

    def result(self) -> FindGroupResult:
        match self.kept:
            case Unreachable():
                return StoreFailed()
            case Groups.Value.ABSENT:
                return NoSuchGroup()
            case Groups.Value.KEPT:
                return GroupFound()
            case _:
                assert_never(self.kept)


class GroupRead(Answer, code=200, shape=Group):
    pass


class GetGroup(Endpoint):
    """Reads one group."""

    route = "GET /groups/{id}"
    by = friend
    takes = {"id": Field(str)}
    needs = ((GroupsCollection, "read"),)
    found: FindGroupResult = From(FindGroup)
    source = "api/internal/app/controllers/groups.go::GroupsController.GetGroup"

    def result(self) -> GroupRead | NotFound | Failed:
        match self.found:
            case NoSuchGroup():
                return NotFound()
            case StoreFailed():
                return Failed()
            case GroupFound():
                return GroupRead()
            case _:
                assert_never(self.found)
