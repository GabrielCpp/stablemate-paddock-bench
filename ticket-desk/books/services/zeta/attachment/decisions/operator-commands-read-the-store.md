story: none
date: 2026-11-19
elements: AttachmentRecord
sources: attachment/app/commands.go::NewRootCmd, attachment/app/seed.go::Container.Seed

The service's program has commands besides `serve` and the scan handler: `seed` stores three sample attachments on the
seeded tickets, and `list`, `get` and `scan-status` print what the store holds. Only an operator inside the stack runs
them, and none changes an attachment a caller made, so the book reaches the service through its gRPC calls alone. The
seeded attachments are not in the model: a cell reads only what it made, and the runtime leaves out every attachment
whose id it never learned.
