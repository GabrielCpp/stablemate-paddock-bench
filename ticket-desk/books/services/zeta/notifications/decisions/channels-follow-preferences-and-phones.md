story: none
date: 2026-11-19
elements: NotificationRecord, DeviceRecord, RegisterDevice, UnregisterDevice
sources: repo://zeta/notifications/handlers/dispatch.go::Dispatch.deliver, repo://zeta/notifications/app/directory.go::userDirectory.Preference

A notification always goes in the app. It also goes by push when the recipient's preference for its kind allows push and they have at least one registered phone, and by SMS when the preference allows SMS and the user service holds a phone number. The stored channels are the ones chosen, not the ones the providers accepted.

The model takes the preferences the user service gives when a person set none: push for every known kind, and SMS for a customer's ticket kinds. A kind the user service does not know, such as one a service sent, has no preference and goes in the app only. The six seed accounts all have phone numbers. A user service book, once written, owns these preferences, and a play that changes a standing account's preferences would change what this book predicts.
