"""The stories a person lives through with the SLA service."""

from .a_call_without_a_token_is_turned_away import ACallWithoutATokenIsTurnedAway
from .a_customer_is_kept_out_of_the_desk import ACustomerIsKeptOutOfTheDesk
from .a_customer_sees_the_clock import ACustomerSeesTheClock
from .a_priority_gets_its_own_policy import APriorityGetsItsOwnPolicy
from .an_admin_tightens_a_policy import AnAdminTightensAPolicy
from .an_agent_opens_for_a_customer import AnAgentOpensForACustomer
from .an_unanswered_ticket_is_escalated import AnUnansweredTicketIsEscalated
from .the_clock_waits_on_the_customer import TheClockWaitsOnTheCustomer
from .the_clock_warns_then_breaches import TheClockWarnsThenBreaches
from .the_queue_sorts_by_breach import TheQueueSortsByBreach

ALL = (ACustomerSeesTheClock, AnAgentOpensForACustomer, TheClockWaitsOnTheCustomer, TheQueueSortsByBreach,
       AnAdminTightensAPolicy, APriorityGetsItsOwnPolicy, AnUnansweredTicketIsEscalated, TheClockWarnsThenBreaches,
       ACustomerIsKeptOutOfTheDesk, ACallWithoutATokenIsTurnedAway)
