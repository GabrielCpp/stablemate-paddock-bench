# Working tickets

See what waits, take a ticket and see it through to its end.

## Use cases

- [U1. Sign in and find the next ticket](#u1-sign-in-and-find-the-next-ticket)
- [U2. Keep a view you use often](#u2-keep-a-view-you-use-often)
- [U3. Take a ticket](#u3-take-a-ticket)
- [U4. Work a ticket to its end](#u4-work-a-ticket-to-its-end)
- [U5. Cancel a ticket](#u5-cancel-a-ticket)
- [U6. Hand a ticket to a colleague](#u6-hand-a-ticket-to-a-colleague)
- [U7. Link a device and an article](#u7-link-a-device-and-an-article)
- [U8. Correct a comment that was refused](#u8-correct-a-comment-that-was-refused)
- [U9. Open a finished ticket](#u9-open-a-finished-ticket)
- [U10. Keep working while a part is down](#u10-keep-working-while-a-part-is-down)

The example: you are an agent in the Workplace team. A customer has just opened a new **Hardware** ticket with priority **Normal**, and you sign in with your company account.

## U1. Sign in and find the next ticket

Start: a browser with no session, and the address of the queue.

1. Open the portal. You land on the company sign-in page. ([sign_in](../staff-sign-in.md#sign_in))
2. Choose your account. The page **Queue** opens with your name in the header. ([sign_in](../staff-sign-in.md#sign_in))
3. Read **At risk** and the number of tickets. The table lists the last updated first. ([list](../queue.md#list))
4. Type the number of the new ticket in **Search tickets** and press **Apply**. ([search](../queue.md#search))

Result: the new ticket is the first row.

## U2. Keep a view you use often

Start: the queue is open and no view is saved.

1. Choose **Critical** under priority and press **Apply**. Every row reads **Critical**. ([list](../queue.md#list))
2. Type `Critical only` under **Name this view** and press **Save view**. A link **Critical only** appears. ([save_view](../queue.md#save_view))
3. Press **Clear**, then press **Critical only**. ([save_view](../queue.md#save_view))

Result: the table shows the critical tickets again and the priority filter reads **Critical**.

## U3. Take a ticket

Start: the new ticket is **Open** and has no assignee.

1. Press **Take it** on its row. The page reads "Assigned to you." ([take](../queue.md#take))
2. Read the row. It names you, and its status is **Triaged**. ([take](../queue.md#take))

Result: the row carries your name and no **Take it** button.

## U4. Work a ticket to its end

Start: the new ticket is open on its page, and you have done nothing on it.

1. Press **Assign to me**. The page reads "Assigned to you." ([assign](../ticket-work.md#assign))
2. Choose **In progress** under **Move to** and press **Move**. The page reads "Status updated." ([move](../ticket-work.md#move))
3. Type `Checked the cable`, choose **Internal** and press **Add comment**. The comment is marked **Internal**. ([comment](../ticket-work.md#comment))
4. Type a question, choose **Public** and press **Add comment**. Then move the ticket to **Pending customer**. The **Resolution** clock reads paused. ([comment](../ticket-work.md#comment))
5. Move it to **Resolved**. The clocks show whether they were met or missed. ([move](../ticket-work.md#move))
6. Move it to **Closed**. The section **Work the ticket** is gone. ([move](../ticket-work.md#move))

Result: the status reads **Closed** and **History** names each change with your name.

## U5. Cancel a ticket

Start: a new ticket that repeats one already open.

1. Type `Duplicate` under **Reason** and press **Cancel ticket**. The page reads "Ticket cancelled." ([cancel](../ticket-work.md#cancel))
2. Read the conversation. An internal comment reads "Cancelled: Duplicate". ([cancel](../ticket-work.md#cancel))

Result: the status reads **Cancelled**, and no form to work or comment is shown.

## U6. Hand a ticket to a colleague

Start: the new ticket is **Open**, and your team lead should know about it.

1. Choose the colleague under **Assign to** and press **Assign**. The page reads "Assignment saved." and names them. ([assign](../ticket-work.md#assign))
2. Choose your team lead under **Add a watcher** and press **Watch**. They appear under **Watchers**. ([watch](../ticket-work.md#watch))
3. Pick them under **Mention**, type a line, choose **Internal** and press **Add comment**. ([comment](../ticket-work.md#comment))

Result: the page names the colleague as assignee, the lead under **Watchers**, and the comment holds `@` and their login.

## U7. Link a device and an article

Start: the new ticket is open, and a device and a published article fit it.

1. Choose the device under **Link a device** and press **Link**. A card appears under **Devices**. ([link](../ticket-work.md#link))
2. Choose the article under **Link an article** and press **Link**. A card appears under **Articles**. ([link](../ticket-work.md#link))
3. Press **Unlink** on the device card. The page reads "Device unlinked." ([link](../ticket-work.md#link))

Result: the ticket shows the article and reads "No device linked."

## U8. Correct a comment that was refused

Start: the new ticket is open and you are about to answer it.

1. Type only spaces and press **Add comment**. The page reads "Write a comment first." ([comment](../ticket-work.md#comment))
2. Attach a file over 10 MB. The page reads "Files are limited to 10 MB." ([comment](../ticket-work.md#comment))
3. Press **Assign** with no colleague chosen. The page reads "Choose who takes the ticket." ([assign](../ticket-work.md#assign))

Result: the conversation reads "No comments yet." and the assignee is unchanged.

## U9. Open a finished ticket

Start: a ticket that was closed or cancelled.

1. Search its number in the queue and open it. ([search](../queue.md#search))
2. Look for a way to change it. There is no **Work the ticket** section and no comment form. ([move](../ticket-work.md#move))

Result: you read the history and the conversation and change no status.

## U10. Keep working while a part is down

Start: the queue is open and the deadline service stops answering.

1. Open the queue again. The strip **At risk** is gone, and the table still lists the tickets. ([list](../queue.md#list))
2. Open a ticket. It opens, and you can still assign and comment. ([assign](../ticket-work.md#assign))

Result: the tickets are still there while the deadlines are away.
