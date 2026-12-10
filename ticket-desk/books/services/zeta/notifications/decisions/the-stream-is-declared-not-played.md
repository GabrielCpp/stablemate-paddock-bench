story: none
date: 2026-11-19
elements: StreamNotifications
sources: repo://zeta/notifications/server/server.go::Server.StreamNotifications

StreamNotifications streams each notification that reaches the caller's inbox after the stream opened. It polls the store once a second and sends a keepalive every 25 seconds. A run plays calls with one answer only, so the book declares the call and never plays it. What it streams is what ListNotifications reads, which the book judges.
