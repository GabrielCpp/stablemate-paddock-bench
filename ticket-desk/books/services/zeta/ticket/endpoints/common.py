"""What every call of the ticket service shares: where it goes, the credential it carries, and the answers it gives
when the ticket is missing or the caller is not signed in."""

from ostler.book import Answer, Bearer, Code, STATUS

from ...shared.answers import NOT_SIGNED_IN

RPC = "ticket.v1.TicketService/"
HOST = "ticket"
AUTH = (Bearer(),)
SERVER = "repo://zeta/ticket/server/server.go::"
CONVERT = "repo://zeta/ticket/server/convert.go::"
GATE = ("repo://zeta/ticket/app/commands.go::NewRootCmd", "repo://zeta/ticket/app/container.go::NewContainer",
        "repo://zeta/ticket/app/container.go::Container.ServeRunner", "repo://zeta/ticket/server/server.go::New",
        "repo://zeta/ticket/server/server.go::Server.Register")

NO_TICKET = Answer(Code.NOT_FOUND, STATUS, "no ticket has this id")
TICKET_REFUSED = (NO_TICKET, NOT_SIGNED_IN)
