# Admin Area

The Admin Area is where an admin sets roles, teams and deadlines and reads the log of changes.

Only an admin sees "Admin" in the header. It has tabs "Users and roles", "Teams", "SLA policies", "Scheduled reports" and "Audit log". An agent who types an admin address is refused. This page covers the settings and the log, and [Report](report.md) covers the scheduled reports.

## Feature

Each tab is a table or a set of cards with a button that saves one thing.

"Users and roles" lists name, email, team and role of each person. "Teams" shows one card per team with its name, lead and members, and a card for a new team. "SLA policies" lists the two targets of each category and priority, and what happens when they are missed.

A setting and a search of the log hold these values.

```text
person      one person of the company
role        what the person may do
name        the name of a team
lead        who leads the team
members     who belongs to it
category    the category of tickets
priority    the priority of tickets
first       the minutes to a first answer
resolution  the minutes to a solution
breach      what happens when a target is missed
policy      one row of targets
kind        the sort of object in the log
id          the number of that object
actor       who made a change
action      which change
```

## Contract

Each save shows a short message, and a refused save keeps the old values.

### `set_role`

Makes a person a customer, an agent or an admin.

For the admin.

- `person`: the row.
- `role`: "Customer", "Agent" or "Admin".

Returns "Role saved." A signed-in person gets the new role when their session renews, at the latest at their next sign-in.

#### Failure modes

- When no role is chosen: the page reads "Choose a role."

### `save_team`

Changes the name, lead and members of a team.

For the admin.

- `name`: 2 to 80 characters.
- `lead`: one agent or admin, or "No lead".
- `members`: agents and admins ticked. The lead is always a member.

Returns "Team saved." A person belongs to one team at most.

#### Failure modes

- When a chosen person is a customer: the change is refused with the reason.

### `create_team`

Makes a new team.

For the admin.

- `name`, `lead`, `members`: as for a saved team.

Returns "Team created." and a card for the team.

#### Failure modes

- When the name is blank: the page reads "Name the team." and nothing is made.
- When the name is taken: the change is refused with the reason.

### `save_policy`

Sets the targets for one category and priority.

For the admin.

- `category`, `priority`: which tickets.
- `first response`, `resolution`: whole minutes of business time, at least 1.
- `breach`: tell the team lead, raise the priority one step, or both.

Returns "Policy saved." A pair with no policy takes the targets of the same priority in another category, else 480 and 2400 minutes.

#### Failure modes

- When a target is not a whole number: the page reads "Give both targets in whole minutes."
- When resolution is shorter than first response: the page reads "resolution must be at least the first response and both positive".

### `remove_policy`

Removes the targets of one pair. Tickets already timed keep their deadline.

For the admin.

- `policy`: the row.

Returns "Policy removed." and the row is gone.

#### Failure modes

- When the policy is already gone: the page shows the reason.

### `read_log`

Shows the changes of one object, oldest first.

For the admin.

- `kind`, `id`: the object, such as a ticket or a device.
- `actor`, `action`: optional, to narrow the list.

Returns rows with when, actor, action, source and the values before and after. The desk keeps every change.

#### Failure modes

- When no id is given: the page reads "Enter a ticket, device or user id to read its chain of changes."
- When the object has no change: the page reads "No events for that object."

## Never knows

The Admin Area sets the rules of the desk. It never knows how an agent follows them. That belongs to [Ticket Work](ticket-work.md).
