from ostler.book import Dependency

viewer = Dependency("services.event-viewer.viewer", settings=("EVCTL_API_URL",))
