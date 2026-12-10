# Hardening Log

## create-group — 2026-08-01

- [adjacent] `createdAt` serialized inconsistently between `POST /groups` (in-process
  `time.Now()`, local-offset, nanosecond precision) and `GET /groups/{id}` (post-Firestore
  round trip, UTC, microsecond precision) for the same instant. Scoped into the story's ACs
  rather than filed to backlog, since both endpoints are on the exact read/write surface this
  story introduced.
