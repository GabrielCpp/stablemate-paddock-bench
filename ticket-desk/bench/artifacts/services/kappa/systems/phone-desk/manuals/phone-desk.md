# Phone app

Ask IT for help from your phone and see where your request stands.

## Use cases

- [U1. Sign in and see where things stand](#u1-sign-in-and-see-where-things-stand)
- [U2. Open a ticket](#u2-open-a-ticket)
- [U3. Report a problem with a device](#u3-report-a-problem-with-a-device)
- [U4. Answer IT on a ticket](#u4-answer-it-on-a-ticket)
- [U5. Reopen a resolved ticket](#u5-reopen-a-resolved-ticket)
- [U6. Find help and say whether it helped](#u6-find-help-and-say-whether-it-helped)
- [U7. Read what happened](#u7-read-what-happened)
- [U8. Come back to the app](#u8-come-back-to-the-app)
- [U9. Carry on without a network](#u9-carry-on-without-a-network)
- [U10. Change the settings and sign out](#u10-change-the-settings-and-sign-out)

The example: you are Dana. You hold three devices, among them a ThinkBook 14, and you have four open tickets. The app is called Ticket Desk on your phone.

## U1. Sign in and see where things stand

Start: the app is installed and you are not signed in.

1. Open the app and tap **Sign in with company account**. Finish on your company's page. ([sign_in](../account.md#sign_in))
2. Read the screen. It says **Hello,** with your name. ([open_home](../home.md#open_home))
3. Tap the **My devices** count. The **Devices** tab opens. ([list_devices](../device.md#list_devices))

Result: **Open tickets** reads 4, **My devices** reads 3, and three device cards are listed.

## U2. Open a ticket

Start: you are signed in and your printer jams.

1. Tap **Tickets**, then **New ticket**. ([list_tickets](../ticket.md#list_tickets))
2. Tap **Open ticket** with nothing typed. The form says **Enter a title** and **Describe the problem**. ([file_ticket](../ticket-form.md#file_ticket))
3. Type `Printer jams 1` under **Title**. Articles may show under **These articles may help**. ([suggest](../ticket-form.md#suggest))
4. Type what happens under **Description**. Leave **Category** on **Software**.
5. To show it, tap **Add a photo**, then **Take a photo** or **Choose from gallery**, and wait for **Ready**. ([add_photo](../ticket-form.md#add_photo))
6. Tap **Open ticket**. The **Ticket** screen shows your title and **Received**. ([file_ticket](../ticket-form.md#file_ticket))
7. Go back to **My tickets**, then to **Home**. ([list_tickets](../ticket.md#list_tickets))

Result: `Printer jams 1` is the first card of **My tickets**, with **Received** and **Software**. **Open tickets** on **Home** reads 5.

## U3. Report a problem with a device

Start: the screen of your ThinkBook 14 flickers.

1. Tap **Devices**. Find the card of the ThinkBook 14 and tap **Report a problem**. ([list_devices](../device.md#list_devices))
2. Type `Screen flickers` under **What is wrong?** and leave **Description** empty. Tap **Send report**. It says **Describe the problem**. ([report_problem](../device.md#report_problem))
3. Type a description and tap **Send report**. It says **Report sent. A ticket is open.** ([report_problem](../device.md#report_problem))

Result: the ticket `Screen flickers` shows the ThinkBook 14 and `LT-1002` under **Devices**, and it is in **My tickets**.

## U4. Answer IT on a ticket

Start: an agent asked you a question, and the ticket shows **Waiting for you**.

1. Tap the ticket in **My tickets**. Read the question under **Comments**. ([open_ticket](../ticket.md#open_ticket))
2. Look at **Service level**. It gives **Resolution by** and says **Timer paused while we wait for you**. No line gives a first response deadline. ([open_ticket](../ticket.md#open_ticket))
3. Type your answer under **Write a reply** and tap **Send reply**. ([reply](../ticket.md#reply))
4. Go back and open the ticket again. ([reply](../ticket.md#reply))

Result: your answer is the last comment, marked **You**, and the status reads **In progress**.

## U5. Reopen a resolved ticket

Start: a ticket was resolved today, and the problem is back.

1. Open the ticket. It shows **Resolved** and a **Reopen ticket** button. ([open_ticket](../ticket.md#open_ticket))
2. Tap **Reopen ticket**. ([reopen](../ticket.md#reopen))
3. Go to **Home**. ([open_home](../home.md#open_home))

Result: the ticket reads **Received**, the button is gone, and **Open tickets** on **Home** went up by 1.

## U6. Find help and say whether it helped

Start: you need access to a shared folder.

1. Tap **Help**. Articles are listed under **Help centre**. ([search](../article.md#search))
2. Type `zzzz` in **Search articles**. It says **No articles found.** ([search](../article.md#search))
3. Replace it with `shared folder`. **Request access to a shared folder** is listed. ([search](../article.md#search))
4. Tap it and read it. Note the number before **found this helpful**. ([read_article](../article.md#read_article))
5. Tap **Yes** under **Was this article helpful?** It says **Thanks for the feedback.** ([rate](../article.md#rate))
6. Go back, open it again and tap **Yes**. It says **Something went wrong**. ([rate](../article.md#rate))

Result: the number is one higher than you noted, and stays there after the second try.

## U7. Read what happened

Start: an agent has just commented on one of your tickets.

1. Tap **Inbox**. The new entry is bold, and the tab shows a count. ([list_notifications](../inbox.md#list_notifications))
2. Tap the entry. Its **Ticket** opens with the comment. ([open_notification](../inbox.md#open_notification))
3. Go back. The entry is no longer bold. ([open_notification](../inbox.md#open_notification))
4. Tap **Mark all read** if it shows. ([mark_all_read](../inbox.md#mark_all_read))
5. Go to **Home**. ([open_home](../home.md#open_home))

Result: no entry is bold, the tab has no count and **Unread** reads 0. With no news at all, the **Inbox** says **You are all caught up.**

## U8. Come back to the app

Start: you are signed in, and you switch to another app. An agent comments on your ticket meanwhile.

1. Return to the app. ([keep_session](../account.md#keep_session))
2. Watch the top of the screen. A banner gives the news within 5 seconds. ([announce](../inbox.md#announce))
3. Tap the banner. The ticket opens with the comment. ([announce](../inbox.md#announce))

Result: the comment is on the screen.

## U9. Carry on without a network

Start: you are signed in and the phone has just lost the network.

1. Tap **Tickets**, then a ticket. It says **Could not load:** with a reason, and shows **Retry**. ([open_ticket](../ticket.md#open_ticket))
2. Turn the network on and tap **Retry**. The ticket shows. ([open_ticket](../ticket.md#open_ticket))
3. Turn the network off, type a reply and tap **Send reply**. It says **Something went wrong**, and your words stay. ([reply](../ticket.md#reply))
4. Turn the network on and tap **Send reply**. ([reply](../ticket.md#reply))

Result: your reply is on the ticket once, and you were never asked to sign in again.

## U10. Change the settings and sign out

Start: you are signed in and on **Home**.

1. Tap the **Settings** button at the top. ([open_home](../home.md#open_home))
2. Under **Notifications**, untick **Text** for **New comments**. **In app** cannot be unticked. ([choose_channel](../account.md#choose_channel))
3. Type `fr-CA` under **Language** and confirm on the keyboard. ([save_setting](../account.md#save_setting))
4. Go back and open **Settings** again. ([save_setting](../account.md#save_setting))
5. Tap **Sign out**. ([sign_out](../account.md#sign_out))

Result: **Text** was still unticked and **Language** still read `fr-CA`, and now the sign-in screen shows **Sign in with company account**.
