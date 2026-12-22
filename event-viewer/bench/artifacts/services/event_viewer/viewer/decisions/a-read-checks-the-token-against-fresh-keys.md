story: none
date: 2026-12-03
elements: CheckSignIn, SigningKeys
status: accepted

The viewer checks each token against the keys the sign-in service publishes, and keeps those
keys for ten minutes. When the keys are old and the sign-in service does not answer, the read
is refused as unavailable. Refusing it as not signed in was rejected, because it would tell
readers that their own token is wrong.
