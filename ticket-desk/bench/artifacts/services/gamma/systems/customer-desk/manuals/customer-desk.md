# The customer desk

Ask IT for help and see where your request stands, without writing to anyone by chat.

## Use cases

- [U1. Sign in and see where things stand](#u1-sign-in-and-see-where-things-stand)
- [U2. Open a ticket with a file](#u2-open-a-ticket-with-a-file)
- [U3. Answer an agent](#u3-answer-an-agent)
- [U4. Reopen a resolved ticket](#u4-reopen-a-resolved-ticket)
- [U5. Find one ticket among many](#u5-find-one-ticket-among-many)
- [U6. Correct a form the desk refused](#u6-correct-a-form-the-desk-refused)
- [U7. Read about a ticket that is over](#u7-read-about-a-ticket-that-is-over)
- [U8. Follow a stale link](#u8-follow-a-stale-link)
- [U9. Keep going while a part of the desk is down](#u9-keep-going-while-a-part-of-the-desk-is-down)

The example: you are Dana, a person of the company with a laptop and a problem.

## U1. Sign in and see where things stand

Start: you are not signed in and you have open tickets.

1. Open the address of **My tickets**. You are sent to the company's sign-in page and see no ticket. ([sign_in](../sign-in.md#sign_in))
2. Sign in with your company account. You land on **My tickets**, and your name is in the header. ([sign_in](../sign-in.md#sign_in))
3. Click **Home**. It greets you by name, counts your open tickets and lists them. ([home](../ticket-list.md#home))

Result: the count such as "2 open tickets" equals the number of cards under **Open tickets**.

## U2. Open a ticket with a file

Start: you are signed in and have a small log file of your router.

1. Click **New ticket** and type a **Title** of at least three characters. "These articles may already help" shows up to three articles. ([suggest](../help-centre.md#suggest))
2. Type a **Description**, and leave **Category** at Software and **Priority** at Normal. ([new_ticket](../ticket.md#new_ticket))
3. Pick your file under **Attachments**. Its name and size are listed. ([new_ticket](../ticket.md#new_ticket))
4. Click **Open ticket**. The ticket's page shows. ([new_ticket](../ticket.md#new_ticket))

Result: the page's heading is your title with the status Open, "Assigned to nobody yet" and your file under **Attachments** with its size.

## U3. Answer an agent

Start: Alex asked you a question on a ticket whose status is Pending customer.

1. Open the ticket. **Conversation** shows the question with Alex's name. **Resolution** reads "paused" with the time left. ([read](../ticket.md#read))
2. Type your answer in **Reply** and click **Send reply**. ([reply](../ticket.md#reply))
3. Reload the page. ([read](../ticket.md#read))

Result: your answer is the last comment, under your name, the status is In progress and **Resolution** no longer reads "paused".

## U4. Reopen a resolved ticket

Start: Alex resolved your ticket less than three days ago, and the problem is back.

1. Open the ticket. The status is Resolved and the page offers **Reopen this ticket**. ([read](../ticket.md#read))
2. Click **Reopen this ticket**. The page says "Ticket reopened." ([reopen](../ticket.md#reopen))
3. Say what is still wrong in **Reply** and click **Send reply**. ([reply](../ticket.md#reply))

Result: after a reload the status is Open, the button is gone and your words are in **Conversation**.

## U5. Find one ticket among many

Start: you have one Triaged ticket among others and no Cancelled one.

1. Click **My tickets**. Every ticket shows, the unfinished ones first. ([all_tickets](../ticket-list.md#all_tickets))
2. Choose Triaged in **Status** and click **Filter**. ([filter](../ticket-list.md#filter))
3. Choose Cancelled and click **Filter**. The page reads "No tickets match." ([filter](../ticket-list.md#filter))

Result: after step 2 the list holds the one Triaged ticket, and a reload keeps it so.

## U6. Correct a form the desk refused

Start: you are on the **New ticket** page and have a file larger than 10 MB.

1. Pick the file. Its name shows with "Files are limited to 10 MB." and it is not listed. ([new_ticket](../ticket.md#new_ticket))
2. Type only spaces as the **Title** and click **Open ticket**. The page warns "A title is required." ([new_ticket](../ticket.md#new_ticket))
3. Type a title and click **Open ticket**. ([new_ticket](../ticket.md#new_ticket))
4. Type only spaces in **Reply** and click **Send reply**. The page warns "Write a reply first." ([reply](../ticket.md#reply))

Result: you have one new ticket, with no file and no comment.

## U7. Read about a ticket that is over

Start: one ticket of yours was resolved in time more than three days ago, and you said nothing since.

1. Open the ticket. The status is Closed. ([read](../ticket.md#read))
2. Look at the foot of the page. It offers neither **Reply** nor **Reopen this ticket**. ([reopen](../ticket.md#reopen))

Result: the status reads Closed and **Resolution** reads "met". A new problem goes into a new ticket.

## U8. Follow a stale link

Start: you are signed in and hold old links to a ticket and an article that do not exist.

1. Open the link. The page shows 404. ([read](../ticket.md#read))
2. Click **Back to the home page**. ([home](../ticket-list.md#home))
3. Open an old link to an article that does not exist. The page shows 404 again. ([read_article](../help-centre.md#read_article))
4. Click **Back to the home page**. ([home](../ticket-list.md#home))

Result: **Home** shows your name and your open tickets.

## U9. Keep going while a part of the desk is down

Start: you are signed in, you have an open ticket with a deadline, and the deadline and article services have stopped.

1. Open the ticket. It still shows its **Resolution** deadline. ([read](../ticket.md#read))
2. Open a new ticket with a title. No article is offered, and **Open ticket** still works. ([new_ticket](../ticket.md#new_ticket))
3. Click **Home**. **Suggested reading** reads "No articles yet." and your tickets still show. ([suggest](../help-centre.md#suggest))

Result: the new ticket is the first card under **Open tickets**.
