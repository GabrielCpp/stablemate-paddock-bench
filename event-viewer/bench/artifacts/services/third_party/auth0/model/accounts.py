from enum import StrEnum
from typing import Any

from ostler.servicebook import State
from services.third_party.auth0.api.users.find import FindUser
from services.third_party.auth0.model.records import User


class Accounts(State[User, Any]):
    """Every account the vendor keeps."""

    where = FindUser

    class Value(StrEnum):
        ABSENT = "absent"
        KEPT = "kept"
