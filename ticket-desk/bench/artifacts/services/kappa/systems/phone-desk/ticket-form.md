# Ticket Form

The Ticket Form takes what a customer types and files it as a new ticket.

A customer opens it from the list of tickets. They give a title, a description, a category and a priority, and may add a device and photos. Help that may answer them shows while they type. This page covers the form, its checks and its photos.

## Contract

The customer fills the form, adds photos and sends it.

### `suggest(title)`

Shows articles that may answer the customer before they file.

For the customer.

- `title`: what is typed so far.

Returns a short list under the title once it has 3 characters, shortly after the typing stops. A tap opens the [article](article.md), and the form keeps what was typed.

#### Failure modes

- When no article fits or none can be fetched: no list shows and the form works as before.

### `add_photo(source)`

Attaches a picture to the ticket being written.

For the customer.

- `source`: the camera or the gallery.

Returns the photo with its name, shown as uploading and then ready. It can be removed.

#### Failure modes

- When the upload fails: the photo says the upload failed and is left out of the ticket.

### `file_ticket(title, description, category, priority, device, photos)`

Files the ticket.

For the customer.

- `title`: 1 to 120 characters.
- `description`: what is wrong. It may not be empty.
- `category`: Hardware, Software, Access, Network or Other. Software is chosen at first.
- `priority`: Low or Normal. Normal is chosen at first.
- `device`: one of the customer's devices, or none.
- `photos`: the photos that are ready.

Returns the new [ticket](ticket.md) as Received, in place of the form, and at the top of the list.

#### Failure modes

- When a title or description is missing or too long: nothing is sent and the field says what to fix.
- When a photo is still uploading: the button stays off until it is done.
- When the ticket cannot be sent: the form keeps everything typed and the customer is told something went wrong.

## Lexicon

- **Photo**: a picture attached to a ticket.

## Never knows

The Ticket Form checks and sends what the customer typed. It never knows who will work the ticket or by when. That belongs to the [Ticket](ticket.md) and IT support.
