from __future__ import annotations

from typing import Literal

from ostler.servicebook import Action, Condition, Gives, Unseen
from services.zeta.ticket.model.tickets import Ticket


class Saved(Gives):
    pass


class ChangedMeanwhile(Gives):
    pass


class SaveOver(Action):
    """Saves a ticket over the one that was read, and gives up when somebody saved it in between."""

    type Outcome = Saved | ChangedMeanwhile
    since: Literal["as it was read", "changed meanwhile"] = Condition(
        {"as it was read": Ticket,
         "changed meanwhile": Unseen(why="the deadline worker saves the ticket between the read and the write", kind="runtime")},
        code="internal/store/table.go::Table.Transact")
    source = "ticket/store/store.go::Save"

    def result(self) -> SaveOver.Outcome:
        if self.since == "changed meanwhile":
            return ChangedMeanwhile()
        return Saved()
