story: none
date: 2026-12-16
elements: StoreEvent, StoredEvents, KeptOnce
status: accepted

The viewer keeps an event once, even when the queue delivers it twice. The queue promises to
deliver at least once, so a second copy is normal. Refusing the copy was rejected, because the
queue would put a good event aside as one that failed.
