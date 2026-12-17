story: none
date: 2026-12-16
elements: ViewerApi, ViewerHandler
status: accepted

The viewer is one program with two commands, and each command runs by itself. A flood of events
then slows the storing and not the reading. Each one also holds only the rights its command uses.
