# expense split

Share the costs of a trip with friends, and find out what each one owes.

## Use cases

- [U1. Start a group](#u1-start-a-group)
- [U2. Record what you paid](#u2-record-what-you-paid)
- [U3. Find out who owes what](#u3-find-out-who-owes-what)
- [U4. Split a bill that does not divide evenly](#u4-split-a-bill-that-does-not-divide-evenly)
- [U5. Correct a bill that was refused](#u5-correct-a-bill-that-was-refused)
- [U6. Record a bill paid by an outsider](#u6-record-a-bill-paid-by-an-outsider)
- [U7. Join a group that already has bills](#u7-join-a-group-that-already-has-bills)
- [U8. Use a group number with a typing mistake](#u8-use-a-group-number-with-a-typing-mistake)

The example: Ana, Ben and Chloe go away for a weekend and call their group `Lake weekend`. They join in that order. Ana pays the dinner, 90 dollars, which is `9000` cents.

## U1. Start a group

Start: three friends with a trip ahead and no group.

1. Send `POST /groups` with the name `Lake weekend`. The group comes back with that name and its number. ([start](../group.md#start))
2. Send `POST /groups/{groupId}/members` once for Ana, once for Ben and once for Chloe. Each one comes back with their name and their own number. ([join](../member.md#join))
3. Send `GET /groups/{groupId}/members`. The three friends are in the list, and nobody else is. ([members](../member.md#members))

Result: the group has its three friends, and each of them has a number.

## U2. Record what you paid

Start: Ana, who just paid the dinner.

1. Send `POST /groups/{groupId}/expenses` with Ana's number, 9000 cents and `Dinner`. The bill comes back with the three as you sent them. ([record](../expense.md#record))
2. Ben records the car the same way, with 6000 cents. ([record](../expense.md#record))
3. Send `GET /groups/{groupId}/expenses`. The car is first and the dinner is second. ([bills](../expense.md#bills))

Result: both bills are in the list, the newest first.

## U3. Find out who owes what

Start: a group of Ana, Ben and Chloe where Ana paid the dinner and nobody paid anything else.

1. Send `GET /groups/{groupId}/settlement`. Ana is owed 6000 cents, Ben owes 3000 and Chloe owes 3000. ([settle](../settlement.md#settle))
2. Ben records the car, 6000 cents. ([record](../expense.md#record))
3. Send `GET /groups/{groupId}/settlement` again. Ana is owed 4000 cents, Ben is owed 1000 and Chloe owes 5000. ([settle](../settlement.md#settle))

Result: each friend reads their own balance, and what is owed adds up to what is due.

## U4. Split a bill that does not divide evenly

Start: a group of Ana, Ben and Chloe with no bill yet.

1. Ben records a coffee of 200 cents. ([record](../expense.md#record))
2. Send `GET /groups/{groupId}/settlement`. Ben is owed 133 cents, Chloe owes 67 and Ana owes 66. ([settle](../settlement.md#settle))

Result: the balances add up to zero, and no cent of the 200 went missing.

## U5. Correct a bill that was refused

Start: Ana, who sent a bill too fast.

1. Send a bill with no payer, 0 cents and a description of spaces. The product names the three fields and what is wrong with each. ([record](../expense.md#record))
2. Send `GET /groups/{groupId}/expenses`. The refused bill is not in the list. ([bills](../expense.md#bills))
3. Send the bill again with the three corrected. It comes back with a number. ([record](../expense.md#record))

Result: the list holds the corrected bill once.

## U6. Record a bill paid by an outsider

Start: Ana, who is in two groups and mixes up her numbers.

1. Send a bill to `Lake weekend` with the number Ana has in the other group. The product answers "payer not found". ([record](../expense.md#record))
2. Send `GET /groups/{groupId}/settlement`. The balances are as they were before. ([settle](../settlement.md#settle))

Result: a bill counts only when a friend of this group paid it.

## U7. Join a group that already has bills

Start: a group of Ana, Ben and Chloe where Ana paid the dinner.

1. Dan joins the group. ([join](../member.md#join))
2. Send `GET /groups/{groupId}/settlement`. Ana is owed 6750 cents, and Ben, Chloe and Dan owe 2250 each. ([settle](../settlement.md#settle))

Result: Dan shares the dinner that was paid before they came.

## U8. Use a group number with a typing mistake

Start: Ben, who copied the number of the group wrong.

1. Send `GET /groups/{groupId}` with the wrong number. The product answers "group not found". ([find](../group.md#find))
2. Send a bill to the wrong number. The product answers "group not found". ([record](../expense.md#record))
3. Send `GET /groups/{groupId}` with the right number. The group comes back with its name. ([find](../group.md#find))

Result: Ben sees that the number was wrong, and no bill was kept.
