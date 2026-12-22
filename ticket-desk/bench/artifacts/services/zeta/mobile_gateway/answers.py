from ostler.servicebook import Answer, Field


class NoCredentials(Answer, code=401, shape={"code": 16, "message": "missing credentials", "details": []}):
    pass


class ForgedToken(Answer, code=401, shape={"code": 16, "message": "invalid token", "details": []}):
    pass


class NotFound(Answer, code=404, shape={"code": 5, "message": Field(str), "details": []}):
    pass


class NotAllowed(Answer, code=403, shape={"code": 7, "message": Field(str), "details": []}):
    pass


class NotNow(Answer, code=400, shape={"code": 9, "message": Field(str), "details": []}):
    pass
