# Claims Desk

Claims Desk keeps the claims that policy holders file, until an adjuster decides each one.

A holder had an accident and wants to know where their claim stands. An adjuster reads every claim of the desk and approves or denies it. The desk has no screen of its own: each person reaches it through a program that sends requests for them, such as a terminal. This page covers the parts, the interfaces between them, the path of one claim, the invariants and what lies outside.

```mermaid
flowchart LR
    holder(["Holder"])
    adjuster(["Adjuster"])
    caller["Caller"]
    claim["Claim"]
    register["Register"]
    decision["Decision"]

    holder -- "1 proof" --> caller
    adjuster -- "2 proof" --> caller
    holder -- "3 claim" --> register
    register -- "4 fields" --> claim
    register -- "5 person" --> caller
    adjuster -- "6 verdict" --> decision
    decision -- "7 decided claim" --> register
```

## Parts

Four parts take a claim from an accident to a verdict.

- [Caller](claims-desk/caller.md): who sends a request, and what they may do.
- [Claim](claims-desk/claim.md): one accident a holder asks money for.
- [Register](claims-desk/register.md): every claim of the desk, kept for good.
- [Decision](claims-desk/decision.md): what an adjuster answers to one claim.

## Interfaces

Each row is one arrow of the diagram. The page it links states the boundary in full.

| # | Who calls whom | What crosses | Form | Stated on |
| --- | --- | --- | --- | --- |
| 1 | holder to caller | the proof from the sign-in service | sent with each request | [Caller](claims-desk/caller.md) |
| 2 | adjuster to caller | the proof from the sign-in service | sent with each request | [Caller](claims-desk/caller.md) |
| 3 | holder to register | the policy, the date, the amount and the story | one request per claim | [Register](claims-desk/register.md) |
| 4 | register to claim | the fields to check | a claim, or a refusal per field | [Claim](claims-desk/claim.md) |
| 5 | register to caller | the person who asks | one question per request | [Caller](claims-desk/caller.md) |
| 6 | adjuster to decision | the verdict and the version that was read | one request per verdict | [Decision](claims-desk/decision.md) |
| 7 | decision to register | the decided claim | one write per verdict | [Register](claims-desk/register.md) |

## How it works

Every claim takes the same path.

1. A holder sends a claim with their proof, and [Caller](claims-desk/caller.md) says who they are.
2. The fields are checked, and one [Claim](claims-desk/claim.md) is made of them.
3. The [Register](claims-desk/register.md) keeps the claim under a number of its own.
4. An adjuster reads the claims of the desk and picks one.
5. A [Decision](claims-desk/decision.md) approves or denies it, and the register keeps the result.
6. The holder reads their claim again and sees the verdict.

The table maps each use case of the manual to the page that explains it.

| Use case | What moves inside | Page |
| --- | --- | --- |
| [U1](claims-desk/manuals/claims-desk.md#u1-file-a-claim) file a claim | the claim is checked and kept | [Register](claims-desk/register.md) |
| [U2](claims-desk/manuals/claims-desk.md#u2-correct-a-claim-that-was-refused) correct a refused claim | each wrong field is named | [Claim](claims-desk/claim.md) |
| [U3](claims-desk/manuals/claims-desk.md#u3-find-out-whether-a-claim-was-already-filed) file the same accident twice | the second one is refused | [Register](claims-desk/register.md) |
| [U4](claims-desk/manuals/claims-desk.md#u4-keep-a-claim-from-other-holders) keep a claim private | the list is cut to one holder | [Caller](claims-desk/caller.md) |
| [U5](claims-desk/manuals/claims-desk.md#u5-decide-a-claim) decide a claim | the verdict is written | [Decision](claims-desk/decision.md) |
| [U6](claims-desk/manuals/claims-desk.md#u6-decide-a-claim-a-colleague-already-decided) two adjusters, one claim | the older reading is refused | [Decision](claims-desk/decision.md) |
| [U7](claims-desk/manuals/claims-desk.md#u7-ask-without-a-good-proof) ask without a good proof | nothing is read | [Caller](claims-desk/caller.md) |
| [U8](claims-desk/manuals/claims-desk.md#u8-find-the-desk-as-you-left-it-after-a-restart) the desk restarts | the claims are read back | [Register](claims-desk/register.md) |

## Invariants

These hold whatever the parts are built from. Each one has the page that owns it.

- Nobody reads or writes a claim without a proof of who they are. [Caller](claims-desk/caller.md) owns it.
- A holder never learns what another holder filed. [Caller](claims-desk/caller.md) owns it.
- One accident on one policy is one claim of its holder. [Register](claims-desk/register.md) owns it.
- A verdict never replaces another one the adjuster has not read. [Decision](claims-desk/decision.md) owns it.
- What the desk answered as kept is still there after a restart. [Register](claims-desk/register.md) owns it.

## Outside

- **Holder**: a person with a policy, who asks for money after an accident.
- **Adjuster**: a person of the insurer who answers claims.
- **Sign In**: where each person gets the proof they send with a request.

## Never knows

Claims Desk keeps claims with their verdicts. It never knows how the money is paid or whether the accident happened. That belongs to the insurer.
