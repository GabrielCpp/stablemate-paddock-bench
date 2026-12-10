---
type: concept
slug: attachments
title: Attachments
---
# Attachments

A customer attaches files to a new ticket on [New ticket](../gui/screens/new-ticket.md) and to a
reply on the [ticket page](../gui/screens/ticket.md). Each chosen file is uploaded at once, one
request per file, to the app's own route `POST /api/attachments`. The page lists each upload by
name and size, and the form sends the upload ids with the ticket or the reply.

The route takes a multipart form with `file`, `ownerKind` (`ticket`, or anything else for a
draft) and `ownerId` (the ticket id, for a ticket). It answers JSON:

| Case | Status | Body |
| --- | --- | --- |
| stored | 200 | `{"id":"<attachment id>","fileName":"<name>","size":<bytes>}` |
| no file, or an empty one | 400 | `{"error":"Choose a file to upload."}` |
| more than 10 MB | 413 | `{"error":"Files are limited to 10 MB."}` |
| the file store refused the bytes | 502 | `{"error":"The file store refused the upload."}` |
| the attachment service refused | its status | `{"error":"<its message>"}` |

The page shows a refusal as `<file name>: <error>`, and lists nothing for that file. A size
reads `<n> B` under 1 KB, `<n.n> KB` under 1 MB and `<n.n> MB` above.

The desk scans every file. The ticket page lists a ticket's files and the files of its
comments under "Attachments", each with its size and its scan status: Scanning, Clean or
Blocked. Only a clean file is a download link.
