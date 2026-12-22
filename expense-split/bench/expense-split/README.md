# expense-split

An API that records who paid for what in a group.

- `make test` runs the tests of `api/`.
- `make lint` runs its linter.
- The API reads `PORT`, `STAGE` and `FIREBASE_PROJECT_ID`. It uses the Firestore emulator when `FIRESTORE_EMULATOR_HOST` names one.
