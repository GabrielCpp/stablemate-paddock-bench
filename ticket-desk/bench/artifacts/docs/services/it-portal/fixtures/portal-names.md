---
type: fixture
slug: portal-names
title: Fresh names
---
# Fresh names

Values no record holds yet, new on every scenario, for the device, article and report schedule
a walk creates through the portal. The walk then changes only what it made.

- provides:
  - tag — an asset tag, `QA-<stamp>`
    - from: [names](#names)
    - read: tag
  - article — an article title, `QA article <stamp>`
    - from: [names](#names)
    - read: article
  - cron — five cron fields whose minute, hour and day of the month come from the stamp
    - from: [names](#names)
    - read: cron
- lifetime: scenario

## Steps

### names

- kind: seed
- run: s=$(date +%s%N); m=$(( s / 1000 % 60 )); h=$(( s / 60000 % 24 )); d=$(( s / 1440000 % 28 + 1 )); printf '{"tag":"QA-%s","article":"QA article %s","cron":"%s %s %s * *"}' "$s" "$s" "$m" "$h" "$d"
