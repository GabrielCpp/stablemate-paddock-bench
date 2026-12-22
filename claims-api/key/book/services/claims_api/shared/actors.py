from ostler.servicebook import Actor, secret
from services.third_party.firebase_auth.sign_in import SignInLongAgo, SignInWithPassword

holder = Actor(
    "holder",
    about="Somebody insured who files claims and follows them.",
    signs_in=SignInWithPassword,
    told={"password": secret("holder"), "returnSecureToken": True},
)
neighbour = Actor(
    "neighbour",
    about="Another insured person, who must not see the holder's claims.",
    signs_in=SignInWithPassword,
    told={"password": secret("neighbour"), "returnSecureToken": True},
)
adjuster = Actor(
    "adjuster",
    about="Somebody at the desk who reads every claim and decides it.",
    signs_in=SignInWithPassword,
    told={"password": secret("adjuster"), "returnSecureToken": True},
)
latecomer = Actor(
    "latecomer",
    about="A holder whose token ran out an hour ago.",
    signs_in=SignInLongAgo,
    told={"password": secret("holder")},
)
forger = Actor("forger", about="Somebody who sends a token the sign-in service never issued.", signs_in=secret())
visitor = Actor("visitor", about="Somebody who sends no token.")
