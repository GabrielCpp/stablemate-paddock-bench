from datetime import date

from ostler.book import Journey

from ..endpoints import (AddWatcher, AssignTicket, CancelTicket, CreateTicket, GetTicket, LinkArticle, LinkAsset,
                         ListMyTickets, ListTickets, RemoveWatcher, ReopenTicket, SearchTickets, SyncSla, TransitionTicket,
                         UnlinkAsset, UpdateTicket)
from ..fixtures import (Mine, article, asset, assign, cancel, edit, filed_under, move, search, sync, tagged, target,
                        watch)
from ..model.cast import ALEX, DANA, SERVICE
from ..model.records import IN_PROGRESS, RESOLVED


class TheClockShowsOnEveryAnswer(Journey):
    """Dana's keyboard drops keys. The SLA service writes its clock onto her ticket at once, so every answer about the
    ticket from then on carries the due times: Dana's read and her own list, the desk's queue and search, and each
    change the desk makes while it works the ticket, resolves it, sees Dana reopen it and finally cancels it because a
    new keyboard is on its way."""

    def steps(self, today: date):
        keys = tagged("keys", title="Keyboard drops keys")
        yield CreateTicket(keys, by=DANA)
        yield SyncSla(sync(keys, response_due="2030-01-02T09:00:00Z", resolution_due="2030-01-04T09:00:00Z"), by=SERVICE)
        yield GetTicket(target(keys), by=DANA)
        yield ListMyTickets(Mine(page_size=1), by=DANA)
        yield ListTickets(filed_under("keys"), by=ALEX)
        yield SearchTickets(search("keys"), by=ALEX)
        yield UpdateTicket(edit(keys, "title", title="Keyboard drops every third key"), by=ALEX)
        yield AddWatcher(watch(keys, "morgan"), by=ALEX)
        yield RemoveWatcher(watch(keys, "morgan"), by=ALEX)
        yield LinkAsset(asset(keys, "AS-2"), by=ALEX)
        yield UnlinkAsset(asset(keys, "AS-2"), by=ALEX)
        yield LinkArticle(article(keys, "KB-5"), by=ALEX)
        yield AssignTicket(assign(keys, "alex"), by=ALEX)
        yield TransitionTicket(move(keys, IN_PROGRESS), by=ALEX)
        yield TransitionTicket(move(keys, RESOLVED), by=ALEX)
        yield ReopenTicket(target(keys), by=DANA)
        yield CancelTicket(cancel(keys, "A new keyboard is on its way."), by=ALEX)
