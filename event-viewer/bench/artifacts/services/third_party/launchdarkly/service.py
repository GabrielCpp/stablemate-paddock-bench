from ostler.servicebook import Entry, Service

service = Service("launchdarkly", about="Keeps feature flags, and tells each service which are on for whom.",
                  documentation=("https://launchdarkly.com/docs",),
                  entries=(Entry("api", "http", address="flags"),),
                  format=1)
