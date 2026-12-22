from ostler.servicebook import Answer, Gives


class NotJson(Gives):
    """What was sent cannot be read as this request."""


class NoName(Gives):
    """The name is empty or only spaces."""


class NoSuchGroup(Gives):
    """No group has this id."""


class StoreFailed(Gives):
    """Firestore cannot be reached."""


class Malformed(Answer, code=400):
    type: str = "about:blank#bad-request"
    title: str = "Bad Request"
    status: int = 400
    detail: str = "invalid JSON body"


class Refused(Answer, code=400):
    type: str = "about:blank#validation-error"
    title: str = "Validation Error"
    status: int = 400
    detail: str = ""


class NotFound(Answer, code=404):
    type: str = "about:blank#not-found"
    title: str = "Not Found"
    status: int = 404
    detail: str = "group not found"


class Failed(Answer, code=500):
    type: str = "about:blank#internal-error"
    title: str = "Internal Server Error"
    status: int = 500
    detail: str = "An unexpected error occurred"
