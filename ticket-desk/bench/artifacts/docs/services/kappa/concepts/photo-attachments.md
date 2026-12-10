---
type: concept
slug: photo-attachments
title: Photo attachments
---
# Photo attachments

A customer adds a photo on [New ticket](../gui/screens/new-ticket.md), from the camera or the
gallery. The picker scales it to at most 2048 pixels wide at quality 85. Its type is the one
the picker reports, else `image/png` for a `.png` name, `image/webp` for `.webp` and
`image/jpeg` otherwise.

The upload runs in three steps:

1. `POST /v1/attachments:start` with the file name, type, size and an empty ticket id. The
   answer holds an upload URL and the new attachment's id.
2. An HTTP `PUT` of the bytes to the upload URL. A status outside 2xx fails the upload.
3. `POST /v1/attachments/{id}:complete` confirms it.

The attachment is a draft until the ticket that lists its id is created. When the upload URL
names a loopback host and the gateway does not, the app swaps in the gateway's host, so a local
stack's storage is reachable from the emulator. The same swap applies to the download URL
[Ticket](../gui/screens/ticket-detail.md) opens for an attachment.

Picking a photo needs the device's camera or a photo in its gallery, which the walk does not
arrange, so the upload itself stays unchecked.
