"""The stories a person lives through with the asset service."""

from .a_call_without_a_token_is_turned_away import ACallWithoutATokenIsTurnedAway
from .a_customer_only_reads_what_they_hold import ACustomerOnlyReadsWhatTheyHold
from .a_laptop_goes_to_a_desk_and_back import ALaptopGoesToADeskAndBack
from .a_licence_is_retired import ALicenceIsRetired
from .a_tag_names_one_asset import ATagNamesOneAsset
from .an_asset_is_corrected import AnAssetIsCorrected
from .the_history_is_read_a_page_at_a_time import TheHistoryIsReadAPageAtATime
from .the_inventory_is_read_a_page_at_a_time import TheInventoryIsReadAPageAtATime

ALL = (ALaptopGoesToADeskAndBack, AnAssetIsCorrected, ALicenceIsRetired, ATagNamesOneAsset, TheInventoryIsReadAPageAtATime,
       TheHistoryIsReadAPageAtATime, ACustomerOnlyReadsWhatTheyHold, ACallWithoutATokenIsTurnedAway)
