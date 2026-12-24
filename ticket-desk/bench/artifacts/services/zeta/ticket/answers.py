from ostler.servicebook import Answer


class MissingCredentials(Answer, code="UNAUTHENTICATED", shape="missing credentials"):
    pass


class InvalidToken(Answer, code="UNAUTHENTICATED", shape="invalid token"):
    pass


class TicketNotFound(Answer, code="NOT_FOUND", shape="ticket <ticket_id> not found"):
    pass


class TicketNotYours(Answer, code="PERMISSION_DENIED", shape="you cannot read ticket <ticket_id>"):
    pass


class AgentsOnly(Answer, code="PERMISSION_DENIED", shape="this action is for agents"):
    pass


class TicketStays(Answer, code="FAILED_PRECONDITION", shape="cannot move ticket <ticket_id> from <before> to <after>"):
    pass


class RecordChanged(Answer, code="FAILED_PRECONDITION", shape="the record changed, retry"):
    pass


class NotResolved(Answer, code="FAILED_PRECONDITION", shape="ticket <ticket_id> cannot be reopened"):
    pass


class TicketFinished(Answer, code="FAILED_PRECONDITION", shape="ticket <ticket_id> is closed"):
    pass


class CustomerOnly(Answer, code="PERMISSION_DENIED", shape="only the customer reopens a ticket"):
    pass
