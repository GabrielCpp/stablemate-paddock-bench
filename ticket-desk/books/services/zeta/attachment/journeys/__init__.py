from .a_blocked_file_is_never_handed_out import ABlockedFileIsNeverHandedOut
from .a_customer_shows_the_agent_her_screen import ACustomerShowsTheAgentHerScreen
from .a_draft_waits_for_its_ticket import ADraftWaitsForItsTicket
from .an_agent_tidies_a_ticket import AnAgentTidiesATicket
from .wrong_turns import WrongTurns

ALL = (ACustomerShowsTheAgentHerScreen, ABlockedFileIsNeverHandedOut, ADraftWaitsForItsTicket, AnAgentTidiesATicket,
       WrongTurns)
