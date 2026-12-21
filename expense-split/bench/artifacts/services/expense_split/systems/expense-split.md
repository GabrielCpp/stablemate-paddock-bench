# Expense Split

Expense Split keeps what a group of friends paid, and says what each one owes or is owed.

Friends share a trip and one person pays for the dinner, another for the car. At the end nobody wants to work out the sums. The product has no screen of its own: a person reaches it through a program that sends requests for them, such as a terminal. This page covers the parts, the interfaces between them, the path from a bill to a balance, the invariants and what lies outside.

```mermaid
flowchart LR
    friend(["Friend"])
    group["Group"]
    member["Member"]
    expense["Expense"]
    settlement["Settlement"]

    friend -- "1 name" --> group
    friend -- "2 name" --> member
    friend -- "3 bill" --> expense
    expense -- "4 payer" --> member
    friend -- "5 question" --> settlement
    settlement -- "6 members" --> member
    settlement -- "7 bills" --> expense
```

## Parts

Four parts take a bill to a balance.

- [Group](expense-split/group.md): the friends who share their costs.
- [Member](expense-split/member.md): one friend of one group.
- [Expense](expense-split/expense.md): one bill a member paid for the group.
- [Settlement](expense-split/settlement.md): what each member owes or is owed.

## Interfaces

Each row is one arrow of the diagram. The page it links states the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | friend to group | the name of the group | one request per group | [Group](expense-split/group.md) |
| 2 | friend to member | the name of the person | one request per person | [Member](expense-split/member.md) |
| 3 | friend to expense | the payer, the amount and what it was for | one request per bill | [Expense](expense-split/expense.md) |
| 4 | expense to member | the payer to look up | one question per bill | [Member](expense-split/member.md) |
| 5 | friend to settlement | the group to settle | one request | [Settlement](expense-split/settlement.md) |
| 6 | settlement to member | the friends of the group | one read per request | [Member](expense-split/member.md) |
| 7 | settlement to expense | the bills of the group | one read per request | [Expense](expense-split/expense.md) |

## How it works

Every trip takes the same path.

1. A friend names a [Group](expense-split/group.md) and gets its number.
2. Each person joins it as a [Member](expense-split/member.md).
3. Whoever pays a bill records it as an [Expense](expense-split/expense.md).
4. The [Settlement](expense-split/settlement.md) splits every bill between all the members and gives each one a balance.

The table maps each use case of the manual to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](expense-split/manuals/expense-split.md#u1-start-a-group) start a group | a group and its members are kept | [Group](expense-split/group.md) |
| [U2](expense-split/manuals/expense-split.md#u2-record-what-you-paid) record a bill | the bill joins the list, newest first | [Expense](expense-split/expense.md) |
| [U3](expense-split/manuals/expense-split.md#u3-find-out-who-owes-what) see who owes what | the bills are split | [Settlement](expense-split/settlement.md) |
| [U4](expense-split/manuals/expense-split.md#u4-split-a-bill-that-does-not-divide-evenly) split an uneven bill | the spare cents are handed out | [Settlement](expense-split/settlement.md) |
| [U5](expense-split/manuals/expense-split.md#u5-correct-a-bill-that-was-refused) correct a refused bill | each wrong field is named | [Expense](expense-split/expense.md) |
| [U6](expense-split/manuals/expense-split.md#u6-record-a-bill-paid-by-an-outsider) a payer from outside | the payer is looked up | [Member](expense-split/member.md) |
| [U7](expense-split/manuals/expense-split.md#u7-join-a-group-that-already-has-bills) join late | every bill is split again | [Settlement](expense-split/settlement.md) |
| [U8](expense-split/manuals/expense-split.md#u8-use-a-group-number-with-a-typing-mistake) a mistyped number | nothing is found | [Group](expense-split/group.md) |

## Invariants

These hold whatever the parts are built from. Each one has the page that owns it.

- What the members of a group owe and are owed adds up to zero. [Settlement](expense-split/settlement.md) owns it.
- No cent of a bill is lost or added when it is split. [Settlement](expense-split/settlement.md) owns it.
- Every bill was paid by a member of its own group. [Expense](expense-split/expense.md) owns it.

## Outside

- **Friend**: a person who shares costs with others and sends the requests.

## Never knows

Expense Split knows who paid and who owes. It never knows who sends a request, and it never moves money. The friends pay each other themselves.
