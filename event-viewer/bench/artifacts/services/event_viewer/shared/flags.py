from ostler.servicebook import Flag
from services.third_party.launchdarkly.flags.operation import turned_flag

show_detail = Flag("show-event-detail", turned_by=turned_flag)
