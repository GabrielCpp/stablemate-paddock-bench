from ostler.servicebook import Actor, secret
from services.third_party.company_sign_in.tokens import TokenOf

customer = Actor(
    "customer", about="An employee who asks IT for help.", signs_in=TokenOf)
colleague = Actor(
    "another customer", about="A second employee, who asks about tickets that somebody else opened.", signs_in=TokenOf)
agent = Actor(
    "agent", about="Somebody of IT who reads every ticket and moves it forward.", signs_in=TokenOf)
forger = Actor(
    "forger", about="Somebody presenting a bearer value that the company's sign-in never made.", signs_in=secret())
