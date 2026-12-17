from ostler.book import Action, Actor, Answer, Endpoint, Field, Opaque, Record, fixture, secret

keeper = Actor("keeper", signs_in=secret("flag-keeper"))
program = Actor("program", signs_in=secret("flag-reader"))

class Turned(Record):
    """What one flag says for one person."""
    key = Field(str)
    person = Field(str)
    value = Field(str)
    read_by = "ReadFlagsInBrowser"
    unique = (("key", "person"),)

class Turn(Action):
    """Turns a flag on or off for one person."""
    takes = {"key": Turned.key, "person": Turned.person, "value": Turned.value}
    source = "https://launchdarkly.com/docs/api/feature-flags/patch-feature-flag"
    def change(self, records, asked):
        for old in records.all(Turned, key=asked.key, person=asked.person):
            return records.update(old, value=asked.value)
        return records.add(Turned, key=asked.key, person=asked.person, value=asked.value)

class TurnFlag(Endpoint):
    """Turns a flag on or off for one person."""
    route = "PATCH /api/v2/flags/{project}/{key}"
    by = keeper
    takes = {**Turn.takes, "project": Field(str, one_of=("default",))}
    does = Turn
    answers = (Answer(200, {"key": Turned.key}),)
    source = "https://launchdarkly.com/docs/api/feature-flags/patch-feature-flag"

@fixture(Turned)
def turned_flag(key, person, on=True):
    """A flag turned on for one person, or off."""
    return (yield TurnFlag.by(keeper, key=key, person=person, value="on" if on else "off"))

class ReadFlags(Endpoint):
    """Sends a program every flag, then each change as it happens."""
    route = "GET /all"
    by = program
    answers = (Answer(200, {"flags": Opaque(dict, why="its form is private to the vendor's library")},
                      stays_open=True),)
    source = "https://launchdarkly.com/docs/sdk/concepts/client-side-server-side"

class ReadFlagsInBrowser(Endpoint):
    """Tells a browser which flags are on for the person who uses it, then each change."""
    route = "GET /eval/{client}/{person}"
    answers = (Answer(200, {"{key}": {"value": Turned.value}}, stays_open=True),)
    source = "https://launchdarkly.com/docs/sdk/concepts/client-side-server-side"

class ReadFlagsOnceInBrowser(Endpoint):
    """Tells a browser the same when it cannot hold a connection open."""
    route = "GET /sdk/evalx/{client}/contexts/{person}"
    answers = (Answer(200, {"{key}": {"value": Turned.value}}),)
    source = "https://launchdarkly.com/docs/sdk/concepts/client-side-server-side"
