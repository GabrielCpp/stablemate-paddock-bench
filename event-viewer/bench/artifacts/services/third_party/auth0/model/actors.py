from ostler.servicebook import Actor, address, secret
from services.third_party.auth0.api.tokens.program import SignInAsProgram

admin = Actor("admin", signs_in=SignInAsProgram,
              told={"client_id": secret("admin-client"), "client_secret": secret("admin"),
                    "audience": address("api", "/api/v2/")})
