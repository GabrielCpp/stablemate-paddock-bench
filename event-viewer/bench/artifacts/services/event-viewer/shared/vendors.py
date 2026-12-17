from ostler.book import Call, Dependency, Flag

auth0 = Dependency("services.third_party.auth0", settings=("AUTH0_DOMAIN",), stood_in_by="sign-in")
launchdarkly = Dependency("services.third_party.launchdarkly", settings=("LD_BASE_URI",),
                          stood_in_by="flags")

show_detail = Flag("show-event-detail", turned_by=launchdarkly.turned_flag)

programs_report = tuple(Call(launchdarkly, each) for each in ("ReportUse", "ReportHealth"))
flags_followed = (Call(launchdarkly, "ReadFlags"),)
pages_report = tuple(Call(launchdarkly, each)
                     for each in ("ReportUseInBrowser", "ReportHealthInBrowser", "ReadGoals",
                                  "ReadFlagsOnceInBrowser"))
