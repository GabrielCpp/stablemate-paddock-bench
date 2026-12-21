# The events page

See what just happened in the company's programs, without asking the people who run them.

## Use cases

- [U1. See what happened last](#u1-see-what-happened-last)
- [U2. Watch an order arrive](#u2-watch-an-order-arrive)
- [U3. Read what an event says](#u3-read-what-an-event-says)
- [U4. Come in for the first time](#u4-come-in-for-the-first-time)
- [U5. Open the page before anything happened](#u5-open-the-page-before-anything-happened)
- [U6. Count an event that was sent twice](#u6-count-an-event-that-was-sent-twice)
- [U7. Look after a busy hour](#u7-look-after-a-busy-hour)
- [U8. Keep reading while the server is down](#u8-keep-reading-while-the-server-is-down)

The example: you work in support and a customer on the phone asks about an order. The order program publishes `OrderPlaced` from `com.example.orders` for each order. You read the page in your browser, signed in with your company account.

## U1. See what happened last

Start: you are signed in and two orders were just placed, one after the other.

1. Open the page. A table named Events shows both orders, each with its type and its source. ([open](../events-page.md#open))
2. Read the table from the top. The later order is above the earlier one. ([newest](../event-list.md#newest))

Result: the first row is the last thing that happened.

## U2. Watch an order arrive

Start: the page is open and the customer is about to place an order.

1. Leave the page open while the customer places the order. The order shows within 15 seconds, and you did not reload. ([refresh](../events-page.md#refresh))

Result: the new order is above the rows that were there before.

## U3. Read what an event says

Start: an order was placed, and details are turned on for you.

1. Open the page. The table has a column named Detail. ([show-event-detail](../detail-switch.md#show-event-detail))
2. Read the row of the order. Its detail names the number of the order. ([show-event-detail](../detail-switch.md#show-event-detail))
3. Have details turned off for you, and leave the page open. The column Detail leaves within 15 seconds. ([show-event-detail](../detail-switch.md#show-event-detail))

Result: the order is still in the table, and nothing on the page names its number.

## U4. Come in for the first time

Start: you have a company account and never opened the page in this browser.

1. Open the page. You are sent to the company's sign-in page, and you see no event. ([sign_in](../sign-in.md#sign_in))
2. Type your email and your password. You come back to the page, and it shows the events. ([sign_in](../sign-in.md#sign_in))
3. Reload the page. It shows the events and does not ask you to sign in again. ([sign_in](../sign-in.md#sign_in))

Result: you read the events with one sign-in.

## U5. Open the page before anything happened

Start: you are signed in and no program has published anything yet.

1. Open the page. It reads "No events yet." and shows no table. ([open](../events-page.md#open))

Result: you know that the page works and that nothing happened.

## U6. Count an event that was sent twice

Start: you are signed in, and the bus brings the same order twice.

1. Open the page. The order has one row. ([store](../delivery.md#store))

Result: you count one order, as the customer placed one.

## U7. Look after a busy hour

Start: you are signed in and 21 orders were placed, one after the other.

1. Open the page. The table has 20 rows. ([newest](../event-list.md#newest))
2. Look for the first of the 21 orders. It is not in the table, and the last one is on the first row. ([newest](../event-list.md#newest))

Result: you see the 20 newest events.

## U8. Keep reading while the server is down

Start: the page is open and shows an order, then the server stops answering.

1. Wait 15 seconds. The page warns "Can't reach the server. Retrying every 5 seconds." and the order is still in the table. ([refresh](../events-page.md#refresh))
2. Wait until the server answers again. The warning leaves within 15 seconds. ([refresh](../events-page.md#refresh))

Result: you never lost the rows you were reading.
