story: none
date: 2026-12-16
elements: ViewerServer, ViewerHandler, ServerRole, HandlerRole

The viewer is one program with two commands, and each command is a deployment of its own. A flood of events then slows the
handler and not the readers, and each deployment holds only the calls its command makes: the server can read the table and
cannot write it, and the handler can write it and cannot read it.
