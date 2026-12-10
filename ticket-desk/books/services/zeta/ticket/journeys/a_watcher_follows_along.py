from datetime import date

from ostler.book import Journey

from ..endpoints import (AddComment, AddWatcher, AssignTicket, CreateTicket, GetTicket, ListComments, RemoveWatcher)
from ..fixtures import assign, comment, internal_note, paging, target, ticket, watch
from ..model.cast import ALEX, CASEY, DANA, MORGAN


class AWatcherFollowsAlong(Journey):
    """Casey's desk phone is dead and Dana shares the desk, so Alex lets Dana follow the ticket. Dana reads it and the
    public conversation, without Alex's internal note, but she cannot speak on it. Casey follows her own ticket too, and
    may not add Dana herself. Dana stops following, and the ticket is closed to her again. Morgan, who never followed
    it, is removed without effect, and nobody can follow it under a name the user service does not know."""

    def steps(self, today: date):
        phone = ticket("Desk phone is dead", description="No dial tone since Monday.")
        yield CreateTicket(phone, by=CASEY)
        yield GetTicket(target(phone), by=DANA)
        yield AddWatcher(watch(phone, "dana"), by=CASEY)
        yield AddWatcher(watch(phone, "dana"), by=ALEX)
        yield AddWatcher(watch(phone, "dana"), by=ALEX)
        yield AssignTicket(assign(phone, "alex"), by=ALEX)
        yield AddComment(comment(phone, "Ordering a new handset."), by=ALEX)
        yield AddComment(internal_note(phone, "Handset stock is low."), by=ALEX)
        yield GetTicket(target(phone), by=DANA)
        yield ListComments(paging(phone), by=DANA)
        yield AddComment(comment(phone, "Mine works fine."), by=DANA)
        yield RemoveWatcher(watch(phone, "morgan"), by=ALEX)
        yield AddWatcher(watch(phone), by=CASEY)
        yield RemoveWatcher(watch(phone, "dana"), by=CASEY)
        yield RemoveWatcher(watch(phone), by=DANA)
        yield GetTicket(target(phone), by=DANA)
        yield AddWatcher(watch(phone, "nobody-by-this-name"), by=ALEX)
        yield GetTicket(target(phone), by=CASEY)
