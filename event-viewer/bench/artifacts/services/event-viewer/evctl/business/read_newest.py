from ostler.book import Action, From, Gives, Impossible, Matches
from ...viewer.state.stored_events import Event
from ...viewer.surface.api.read_events import ReadEvents

class ReadNewest(Action):
    """Asks the viewer for its newest events, and keeps only those of one type when it is given."""
    type = Matches(Event.type, default="every type", code="evctl/main.go::list")
    answer = From(ReadEvents, "unreachable", "not a list of events", code="evctl/main.go::list")
    source = "evctl/main.go::list"

    def result(type, answer):
        if answer == "unreachable" or answer == "not a list of events":
            return answer
        if answer.code != 200:
            return Gives("refused", code=answer.code, said=answer.shape)
        if type == "every type":
            return Gives("the events", events=answer.events)
        if type == "in the list" and answer.events == "none":
            return Impossible("an empty list holds no type")
        if type == "only past the cut" and answer.events != "21, the oldest cut":
            return Impossible("nothing was cut")
        return Gives("the events", events="those of the type" if type == "in the list" else "none")
