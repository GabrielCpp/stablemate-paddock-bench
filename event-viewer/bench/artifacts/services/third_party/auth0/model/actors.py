from ostler.book import Actor, address, secret
from ..api.tokens.operation import SignInAsProgram

admin = Actor("admin", signs_in=SignInAsProgram,
              told={"client_id": secret("admin-client"), "client_secret": secret("admin"),
                    "audience": address("api", "/api/v2/")})
