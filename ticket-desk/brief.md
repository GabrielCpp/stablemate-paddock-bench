# Ticket Desk

We run IT support for a mid-size company. Employees (we call them customers) report problems and
requests. IT agents pick them up, work them, and close them. Today this runs over email and a
shared spreadsheet. We are replacing it with a small product of our own.

## Who uses it

- A **customer** opens a ticket, follows its progress, replies when an agent asks a question, and
  is told when it is resolved. Customers use a web page from their desk or the phone app.
- An **agent** sees the queue, triages, assigns tickets to themselves or a colleague, asks the
  customer questions, resolves and closes. Agents use an internal portal.
- An **admin** manages who is an agent.

Everyone signs in with the company identity provider (OpenID Connect). Nobody has a local password.

## The ticket

A ticket has a title, a description, a category, a priority, a status, the customer who opened it,
the agent and team it is assigned to (or none), the devices it is about, the people watching it,
attachments, and a thread of comments, some of them internal to IT. Status goes `open` → `triaged`
→ `in_progress` → `pending_customer` → `resolved` → `closed`. An agent moves it forward. A customer
replying to a `pending_customer` ticket puts it back to `in_progress`. A `resolved` ticket closes
itself after a while if the customer says nothing, or the customer reopens it. Every ticket has a
response and a resolution deadline from an SLA policy, and a breached deadline escalates.

Around the ticket: an inventory of the company's devices and who holds them, a knowledge base
agents write and customers search, an audit trail of every change, and reports for the IT lead.

## Notifications

When something happens on a ticket, a device or a deadline that a party or a watcher should know
about, that person gets a text message through our messaging provider, a push on the phone app,
and an entry in their in-app inbox, by their own preferences. Nobody is told about their own
action.

## Shape

- Three repositories, owned by three small teams:
  - `gamma`: the web frontends, a yarn workspace: `customer-ui` and `it-portal` as SvelteKit
    apps whose server side calls the backend over gRPC, a shared `common` package, the generated
    `protobuf` clients, and the Terraform plus Helm chart that deploys them.
  - `kappa`: the customer phone app in Flutter, Android and iOS, talking REST to one backend
    service made for it.
  - `zeta`: the backend, Go microservices on gRPC, data in DynamoDB and S3, deployed to Kubernetes
    with Terraform and one Helm chart per deployable: `ticket`, `user`, `notifications`, `asset`,
    `sla`, `knowledge`, `attachment`, `audit`, `reporting`, `mobile-gateway`, `dynamostream`, plus
    `tf` and `charts`.
- Every API is defined once as protobuf in `zeta/proto`. Every client, in every repository, is
  generated from that folder and committed.
- Every backend service is one cobra binary that can start its gRPC server, or one or many of its
  handlers. Each server and each handler runs in its own container.
- The browser talks to the SvelteKit server of its app, and that server talks gRPC to the domain
  services. The phone talks REST to `mobile-gateway`, which composes each screen from the domain
  services. gRPC stays inside the cluster. Every service checks the identity provider's token itself.
- DynamoDB streams on the tables feed `dynamostream`, which publishes `*.changed` events on
  EventBridge. Handlers behind SQS queues do the rest: notifications, SLA timers, audit, scans.
- Local development runs the whole backend with Docker Compose and Floci, a local AWS emulator.

The ecosystem as it stands, service by service, is in `ecosystem.md` beside this brief.
