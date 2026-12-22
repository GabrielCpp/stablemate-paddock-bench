from ostler.servicebook import Actor
from services.third_party.company_sign_in.tokens import TokenOf

customer = Actor(
    "customer", about="An employee who asks IT for help.", signs_in=TokenOf)
