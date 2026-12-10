story: none
date: 2026-11-19
elements: NotificationRecord, DeviceRecord
sources: repo://zeta/notifications/app/commands.go::NewRootCmd

The service's binary also has operator commands: `list` and `get` print notifications from the table, `seed` registers Casey's phone and `tail` prints the tap queue. They are for an operator at a shell inside the stack and reach no user, so the book names them in the sources of the records they read and write and plays them through no surface.
