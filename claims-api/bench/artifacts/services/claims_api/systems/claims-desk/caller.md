# Caller

A caller is the person behind one request, as the sign-in service vouches for them.

A holder reads and files their own claims. An adjuster reads every claim and decides them. The sign-in service says which of the two a person is, so a request that claims a role by itself gains nothing. This page covers how a person is recognised and what each one may open.

## Lexicon

- **Proof**: what the sign-in service gives a person, and what shows the desk who they are. It works for one hour.

## Contract

Two items stand in front of every other one of the desk.

### `recognise`

Reads the proof that comes with a request.

For the holder and the adjuster.

- `proof`: the proof of the person.

Returns the person and their role. The insurer makes a person an adjuster at the sign-in service. Everyone else is a holder.

#### Failure modes

- When no proof comes with the request: the desk answers "Unauthorized" and shows no claim. The person signs in to get a proof, then sends the request again.
- When the proof is out of date, damaged or made for another product: the desk answers "Unauthorized" and shows no claim. The person signs in again for a new proof. The answer never repeats the proof, because answers end up in logs that other people read.

### `may_open`

Says whether the person may see one [Claim](claim.md).

For the holder and the adjuster.

- `claim`: the claim they ask for.

Returns yes for an adjuster and for the holder who filed the claim. Two holders who share a policy still see their own claims only.

#### Failure modes

- When a holder asks for the claim of another holder: the desk answers "Not Your Claim" and shows none of its fields.

## Never knows

Caller says who asks. It never knows what a claim holds beyond who filed it. That belongs to [Claim](claim.md).
