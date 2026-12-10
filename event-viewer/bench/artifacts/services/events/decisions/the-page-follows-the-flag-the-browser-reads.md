story: none
date: 2026-12-03
elements: EventList, OpenEventList, DetailFollowsTheFlag

The page reads `show-event-detail` in the browser, through the client SDK, and streams its changes. The Detail column
follows that read, not the `detail` field the API sends. The run compares the page's read for the EventList gate. The
API's read of the same flag shows in the report as not compared.

The page asks the API again every 5 seconds. A failed call shows the banner "Can't reach the server. Retrying every 5
seconds." and keeps the list it had. A flag service the browser cannot reach hides the Detail column and says so.

Each reader signs in on the sign-in service's own form. The page surface clears the browser's cookies and storage
before a reader other than the last one signs in, so the page never shows one reader's flag to another.

The sign-in service serves one host, `event-viewer-zeroauthy.localhost:18443`. The browser and the API both reach it by
that name, so the token's issuer matches for both.
