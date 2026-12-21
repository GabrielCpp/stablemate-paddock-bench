# claims desk

File a claim after an accident, follow it, and decide the claims of others when you are an adjuster.

## Use cases

- [U1. File a claim](#u1-file-a-claim)
- [U2. Correct a claim that was refused](#u2-correct-a-claim-that-was-refused)
- [U3. Find out whether a claim was already filed](#u3-find-out-whether-a-claim-was-already-filed)
- [U4. Keep a claim from other holders](#u4-keep-a-claim-from-other-holders)
- [U5. Decide a claim](#u5-decide-a-claim)
- [U6. Decide a claim a colleague already decided](#u6-decide-a-claim-a-colleague-already-decided)
- [U7. Ask without a good proof](#u7-ask-without-a-good-proof)
- [U8. Find the desk as you left it after a restart](#u8-find-the-desk-as-you-left-it-after-a-restart)

The example: your policy is `POL-7`, and a branch fell on your car on `2026-03-14`. You ask for 1,250 dollars, which is `125000` cents. You signed in, and every request carries your proof.

## U1. File a claim

Start: a holder with an accident to report and nothing filed for it.

1. Send `POST /api/claims` with `policy_number`, `incident_date`, `amount_cents` and `description`. The desk answers with your claim: its number, your four fields as you wrote them, the status `Submitted` and the version 1. ([file](../register.md#file))
2. Send `GET /api/claims/{id}` with that number. The same claim comes back. ([open](../register.md#open))
3. Send `GET /api/claims`. Your claim is in the list once. ([list](../register.md#list))

Result: you hold the number of a claim that the desk shows you again whenever you ask.

## U2. Correct a claim that was refused

Start: a holder who typed the claim in a hurry.

1. Leave the policy number out by mistake, and send the date `14/03/2026`, an amount of 0 and no description. The desk names the four fields, each with a sentence that says what it needs. ([check_fields](../claim.md#check_fields))
2. Send `GET /api/claims`. The refused claim is not in the list. ([list](../register.md#list))
3. Send the claim again with the four fields corrected. The desk answers with the claim and its number. ([file](../register.md#file))

Result: one claim is filed, with the corrected fields.

## U3. Find out whether a claim was already filed

Start: a holder who filed a claim last week and no longer remembers it.

1. Send the claim for the same policy and the same day, with an amount of 90000. The desk answers "Duplicate Claim". ([file](../register.md#file))
2. Send `GET /api/claims`. The list holds one claim for that policy and that day, with the amount you asked for the first time. ([list](../register.md#list))

Result: the accident is filed once, and the first claim is as you left it.

## U4. Keep a claim from other holders

Start: two holders share one policy, and each of them filed a claim on it.

1. The first holder sends `GET /api/claims`. The list holds their own claim, and the claim of the other holder is not there. ([may_open](../caller.md#may_open))
2. The first holder sends `GET /api/claims/{id}` with the number of the other claim. The desk answers "Not Your Claim" and shows none of its fields. ([may_open](../caller.md#may_open))
3. An adjuster sends `GET /api/claims`. Both claims are in the list. ([list](../register.md#list))

Result: each holder sees their own claim, and the adjuster sees both.

## U5. Decide a claim

Start: an adjuster, and a claim that a holder just filed.

1. The adjuster sends `GET /api/claims/{id}`. The claim is `Submitted`, at version 1. ([open](../register.md#open))
2. The adjuster sends `POST /api/claims/{id}/decision` with `approve`, the version 1 and a note. The claim comes back `Approved`, at version 2, with the note. ([decide](../decision.md#decide))
3. The holder sends `GET /api/claims/{id}`. They see `Approved` and the note. ([open](../register.md#open))
4. The holder sends a decision for a number that no claim has. The desk answers "Adjusters Only". ([decide](../decision.md#decide))

Result: the holder reads the verdict on their own claim and can't give one.

## U6. Decide a claim a colleague already decided

Start: two adjusters who both read the same claim at version 1.

1. The first adjuster approves the claim with the version 1. The claim comes back `Approved`, at version 2. ([decide](../decision.md#decide))
2. The second adjuster denies it with the version 1. The desk answers "Stale Decision". ([decide](../decision.md#decide))
3. The second adjuster sends `GET /api/claims/{id}`. The claim is still `Approved`, at version 2. ([open](../register.md#open))
4. The second adjuster denies it with the version 2. The claim comes back `Denied`, at version 3. ([decide](../decision.md#decide))

Result: the second verdict landed only after its adjuster had read the first.

## U7. Ask without a good proof

Start: a person whose program sends no proof, or an old one.

1. Send `GET /api/claims` with no proof. The desk answers "Unauthorized" and shows no claim. ([recognise](../caller.md#recognise))
2. Send a claim with a proof that is out of date. The desk answers "Unauthorized", and the answer does not repeat the proof. ([recognise](../caller.md#recognise))
3. Sign in again and send `GET /api/claims`. The claim of step 2 is not in the list. ([recognise](../caller.md#recognise))

Result: nothing was read and nothing was filed until you had a good proof.

## U8. Find the desk as you left it after a restart

Start: a claim that an adjuster approved, and a desk about to be updated.

1. The desk restarts. ([file](../register.md#file))
2. The holder sends `GET /api/claims/{id}`. The claim is still `Approved`, at version 2, with its note. ([decide](../decision.md#decide))

Result: neither the claim nor its verdict was lost.
