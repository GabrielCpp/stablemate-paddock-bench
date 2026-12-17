story: none
date: 2026-12-17
elements: MakeKey, EvctlNewKey
status: accepted

The sign-in service publishes the next key before it signs with it. After one rotation the API
may already hold the key in use, so nothing is tried. evctl rotates twice, and the key in use is
then one the API has never read.
