# evctl

Check from a terminal that events still arrive, and replace the key that signs readers in.

## Use cases

- [U1. Check the whole path](#u1-check-the-whole-path)
- [U2. List one type of event](#u2-list-one-type-of-event)
- [U3. Replace the key that signs readers in](#u3-replace-the-key-that-signs-readers-in)
- [U4. Correct a command typed wrong](#u4-correct-a-command-typed-wrong)

The example: you run Event Viewer, and a reader says that nothing arrives. Your terminal holds the address of the list and your own proof. The test order is number 1001.

## U1. Check the whole path

Start: a terminal, and no idea which part is broken.

1. Type `evctl send --order 1001`. It prints `sent OrderPlaced` and the id of the event. ([send](../evctl.md#send))
2. Type `evctl list`. Within 15 seconds a line shows the same id, with `OrderPlaced` and `com.example.orders`. ([list](../evctl.md#list))

Result: the line of your order is the first of the list, so the path works.

## U2. List one type of event

Start: an order and an event of another type were just published.

1. Type `evctl list --type OrderPlaced`. The order is printed. ([list](../evctl.md#list))

Result: every line printed is an `OrderPlaced`, and the other event is not there.

## U3. Replace the key that signs readers in

Start: the company changes the key from time to time, and you hold a proof made with the one in use.

1. Type `evctl new-key`. It prints the name of the new key. ([new-key](../evctl.md#new-key))
2. Ask the sign-in service for a new proof, put it in `EVCTL_TOKEN` and type `evctl list`. Within 15 seconds it prints the events. ([replace_key](../sign-in.md#replace_key))
3. Type `evctl list` with the old proof. It prints the events too. ([replace_key](../sign-in.md#replace_key))

Result: new proofs carry the new key, and nobody who was signed in is sent away.

## U4. Correct a command typed wrong

Start: a terminal, and a command typed from memory.

1. Type `evctl send`. It prints `usage: evctl send --order ID` and fails. ([send](../evctl.md#send))
2. Type `evctl sned --order 1001`. It names `sned` as unknown and lists the commands it knows. ([send](../evctl.md#send))

Result: no order was sent.
