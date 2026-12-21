# Decision

A decision is the answer an adjuster gives to one claim.

An adjuster reads a claim, thinks, then answers. A colleague may answer the same claim in the meantime, so a decision names the version of the claim it rests on. This page covers how a verdict is given and when it is refused.

## Lexicon

- **Approve**: say yes to the claim.
- **Deny**: say no to the claim.
- **Note**: a sentence the holder reads beside the verdict.

## Contract

One item gives a verdict.

### `decide`

Approves or denies one [Claim](claim.md).

For the adjuster.

- `id`: the number of the claim.
- `decision`: `approve` or `deny`.
- `version`: the version of the claim the adjuster read.
- `note`: a sentence for the holder. It may be left out.

Returns the claim with the status `Approved` or `Denied`, its version one higher and the note. The verdict is still there after the desk restarts.

#### Failure modes

- When a holder tries it: the desk answers "Adjusters Only", whether the claim exists or not. A holder can't learn which numbers are in use that way.
- When the claim changed after the adjuster read it: the desk answers "Stale Decision" and keeps the verdict that is there. The adjuster opens the claim again, then decides.
- When the verdict or the version is missing or wrong: the desk names each wrong field and changes nothing.
- When no claim has that number: the desk answers "No Such Claim".

## Never knows

A decision changes one claim. It never knows who filed it or whether they were paid. The first belongs to [Claim](claim.md) and the second to the insurer.
