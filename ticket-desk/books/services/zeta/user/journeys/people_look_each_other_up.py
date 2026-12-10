from datetime import date

from ostler.book import Journey

from ..endpoints import GetMe, GetUser
from ..fixtures import myself, person
from ..model.cast import ADMIN, ALEX, CASEY, DANA, SYSTEM


class PeopleLookEachOtherUp(Journey):
    """Casey opens her profile and sees her email and phone. She looks up Alex, the agent on her
    ticket, and sees his name but neither his email nor his phone. Alex looks Casey up and sees her
    email, not her phone; the notifications service looks her up and sees both. Dana finds herself
    by her handle typed in capitals, and Ada finds Morgan by his email typed in capitals. A handle
    nobody has and an empty one find nobody, and a service has no profile of its own."""

    def steps(self, today: date):
        yield GetMe(by=CASEY)
        yield GetUser(person("casey"), by=CASEY)
        yield GetUser(person("alex"), by=CASEY)
        yield GetUser(person("casey"), by=ALEX)
        yield GetUser(person("casey"), by=SYSTEM)
        yield GetUser(person("DANA"), by=DANA)
        yield GetUser(person("Morgan@Example.com"), by=ADMIN)
        yield GetUser(person("nobody"), by=ADMIN)
        yield GetUser(person("nobody@example.com"), by=ADMIN)
        yield GetUser(myself(), by=ADMIN)
        yield GetMe(by=SYSTEM)
