from ostler.servicebook import Actor, secret
from services.third_party.firebase_auth.sign_in import SignInLapsed, SignInWithPassword

holder = Actor(
    "holder",
    about="A policy holder who files claims and reads them back.",
    signs_in=SignInWithPassword,
    told={"password": secret("holder"), "returnSecureToken": True},
)
neighbour = Actor(
    "another holder",
    about="A second policy holder, who asks about claims that somebody else filed.",
    signs_in=SignInWithPassword,
    told={"password": secret("neighbour"), "returnSecureToken": True},
)
adjuster = Actor(
    "adjuster",
    about="Somebody of the insurer who reads every claim and decides it.",
    signs_in=SignInWithPassword,
    told={"password": secret("adjuster"), "returnSecureToken": True},
)
colleague = Actor("another adjuster", about="A second adjuster, who decides claims that a first one also reads.", signs_in=SignInWithPassword, told={"password": secret("colleague"), "returnSecureToken": True})
lapsed = Actor(
    "lapsed holder",
    about="The same person as the holder, presenting a token whose expiry has passed.",
    signs_in=SignInLapsed,
    told={"password": secret("holder"), "returnSecureToken": True},
)
forger = Actor(
    "forger",
    about="Somebody presenting a bearer value that the identity provider never made.",
    signs_in=secret(),
)
