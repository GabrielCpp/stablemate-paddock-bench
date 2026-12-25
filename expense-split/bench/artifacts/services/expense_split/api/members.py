from typing import assert_never

from ostler.servicebook import Action, Answer, Endpoint, Field, From, Gives, Listed, Unreachable, Validate, Writes
from services.expense_split.api.groups import FindGroup, FindGroupResult, GroupFound
from services.expense_split.api.model.groups import GroupsCollection, Member, Members, MembersCollection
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


class MemberAdded(Gives):
    """The person is in the group."""


type TakeInMemberResult = NotJson | NoName | NoSuchGroup | StoreFailed | MemberAdded


class TakeInMember(Action):
    """Puts a person in a group, under a name with no space around it."""

    checked = Validate(
        {"name": Member.name},
        refused=NoName(),
        by_kind={"type": NotJson()},
        code="api/internal/core/services/member/service.go::Service.Add",
    )
    group: FindGroupResult = From(FindGroup)
    source = "api/internal/core/services/member/service.go::Service.Add"

    def result(self) -> TakeInMemberResult | tuple[MemberAdded, Writes]:
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                return MemberAdded(), Writes(Members, Members.Value.KEPT)
            case _:
                assert_never(self.group)


class MemberReply(Answer, code=201, shape=Member):
    pass


class AddMember(Endpoint):
    """Adds a person to a group."""

    route = "POST /groups/{groupId}/members"
    by = friend
    takes = {"groupId": Field(str), "name": Member.name}
    needs = ((GroupsCollection, "read"), (MembersCollection, "write"))
    added: TakeInMemberResult = From(TakeInMember)
    source = "api/internal/app/controllers/members.go::MembersController.AddMember"

    def result(self) -> MemberReply | Malformed | Refused | NotFound | Failed:
        match self.added:
            case NotJson():
                return Malformed()
            case NoName():
                return Refused(detail='invalid member: {"name":"must not be empty or whitespace-only"}')
            case NoSuchGroup():
                return NotFound()
            case StoreFailed():
                return Failed()
            case MemberAdded():
                return MemberReply()
            case _:
                assert_never(self.added)


class MembersGathered(Gives):
    """Everybody in the group."""

    empty: bool = False


type GatherMembersResult = NoSuchGroup | StoreFailed | MembersGathered


class GatherMembers(Action):
    """Gathers the members of a group."""

    group: FindGroupResult = From(FindGroup)
    kept: Members.Value = From(
        Members,
        code=(
            "api/internal/io/db/member_repository.go::MemberRepository.ListByGroup",
            "api/internal/io/db/repository.go::inGroup",
        ),
    )
    source = "api/internal/core/services/member/service.go::Service.List"

    def result(self) -> GatherMembersResult:
        match self.group:
            case NoSuchGroup() | StoreFailed():
                return self.group
            case GroupFound():
                return MembersGathered(empty=self.kept == Members.Value.ABSENT)
            case _:
                assert_never(self.group)


class MemberList(Answer, code=200, shape=Listed(Member)):
    pass


class ListMembers(Endpoint):
    """Lists the members of a group."""

    route = "GET /groups/{groupId}/members"
    by = friend
    takes = {"groupId": Field(str)}
    needs = ((GroupsCollection, "read"), (MembersCollection, "read"))
    gathered: GatherMembersResult = From(GatherMembers)
    source = "api/internal/app/controllers/members.go::MembersController.ListMembers"

    def result(self) -> MemberList | NotFound | Failed:
        match self.gathered:
            case NoSuchGroup():
                return NotFound()
            case StoreFailed():
                return Failed()
            case MembersGathered():
                return MemberList()
            case _:
                assert_never(self.gathered)
