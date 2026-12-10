# View model dependency graph

Every screen has one view model. Screens watch only that view model.
Edges below are `ref.watch`, `ref.read`, `ref.listen` or `ref.invalidate` calls, with the getter or call site that holds them.

## Screens

```text
auth/sign_in_screen.dart                                       -> signInViewModelProvider
features/shell/screens/main_shell.dart                         -> shellViewModelProvider
features/home/screens/home_screen.dart                         -> homeViewModelProvider
features/tickets/screens/ticket_list_screen.dart               -> ticketListViewModelProvider
features/tickets/screens/new_ticket_screen.dart                -> newTicketViewModelProvider
features/tickets/screens/ticket_detail_screen.dart             -> ticketDetailViewModelProvider(ticketId)
features/help/screens/help_screen.dart                         -> helpViewModelProvider
features/help/screens/article_screen.dart                      -> articleViewModelProvider(articleId)
features/devices/screens/devices_screen.dart                   -> devicesViewModelProvider
features/devices/screens/report_problem_screen.dart            -> reportProblemViewModelProvider(assetId)
features/inbox/screens/inbox_screen.dart                       -> inboxViewModelProvider
features/settings/screens/settings_screen.dart                 -> settingsViewModelProvider
features/notifications/widgets/notification_banner_host.dart   -> notificationBannerViewModelProvider
```

## View models

```text
signInViewModelProvider             -> authStoreProvider.notifier             read   via _authStore
shellViewModelProvider              -> notificationsStoreProvider (select)    watch  unreadCount
homeViewModelProvider               -> gatewayClientProvider                  read   via _client
homeViewModelProvider               -> notificationsStoreProvider (select)    watch  arrivals
ticketListViewModelProvider         -> ticketsStoreProvider.future            watch  via _tickets
ticketListViewModelProvider         -> ticketsStoreProvider.notifier          read   via _ticketsStore
ticketListViewModelProvider         -> ticketSortStoreProvider                watch  via _sortOrder
ticketListViewModelProvider         -> ticketSortStoreProvider.notifier       read   via _sortStore
newTicketViewModelProvider          -> gatewayClientProvider                  read   via _client
newTicketViewModelProvider          -> attachmentUploaderProvider             read   via _uploader
newTicketViewModelProvider          -> photoPickerProvider                    read   via _picker
newTicketViewModelProvider          -> ticketsStoreProvider                   invalidate
ticketDetailViewModelProvider       -> ticketDetailStoreProvider(id).future   watch  via _detail
ticketDetailViewModelProvider       -> ticketDetailStoreProvider(id).notifier read   via _store
helpViewModelProvider               -> gatewayClientProvider                  read   via _client
articleViewModelProvider            -> gatewayClientProvider                  read   via _client
devicesViewModelProvider            -> gatewayClientProvider                  read   via _client
reportProblemViewModelProvider      -> gatewayClientProvider                  read   via _client
reportProblemViewModelProvider      -> ticketsStoreProvider                   invalidate
inboxViewModelProvider              -> gatewayClientProvider                  read   via _client
inboxViewModelProvider              -> notificationsStoreProvider (select)    watch  arrivals
inboxViewModelProvider              -> notificationsStoreProvider.notifier    read   via _notificationsStore
settingsViewModelProvider           -> gatewayClientProvider                  read   via _client
settingsViewModelProvider           -> authStoreProvider.notifier             read   via _authStore
notificationBannerViewModelProvider -> notificationsStoreProvider (select)    watch  via _current
notificationBannerViewModelProvider -> notificationsStoreProvider.notifier    read   via _notificationsStore
```

## Stores and services

```text
authStoreProvider                   -> initialSessionProvider                 watch
authStoreProvider                   -> identityProviderProvider               read
authStoreProvider                   -> sessionStorageProvider                 read
ticketsStoreProvider                -> gatewayClientProvider                  read
ticketsStoreProvider                -> notificationsStoreProvider (select)    listen arrivals
ticketDetailStoreProvider           -> gatewayClientProvider                  read
ticketDetailStoreProvider           -> notificationsStoreProvider             listen, read
ticketDetailStoreProvider           -> ticketsStoreProvider                   invalidate
ticketDetailStoreProvider           -> appConfigProvider                      read   storage URL rewrite
notificationsStoreProvider          -> authStoreProvider                      watch, read
notificationsStoreProvider          -> authStoreProvider.notifier             read   refresh after UNAUTHENTICATED
notificationsStoreProvider          -> gatewayClientProvider                  read
attachmentUploaderProvider          -> appConfigProvider                      watch
attachmentUploaderProvider          -> gatewayClientProvider                  watch
gatewayClientProvider               -> gatewayChannelProvider                 watch
gatewayClientProvider               -> authStoreProvider                      read   inside the token callback
gatewayClientProvider               -> authStoreProvider.notifier             read   inside the refresh callback
gatewayChannelProvider              -> appConfigProvider                      watch
identityProviderProvider            -> appConfigProvider                      watch
routerProvider                      -> authStoreProvider                      read, listen
```

The `gatewayClientProvider -> authStoreProvider` edges read at call time, inside closures.
Nothing in `authStoreProvider` reads `gatewayClientProvider`, so the edges cannot close a loop.
`authStoreProvider` reaches the issuer through `identityProviderProvider`, never through the gateway.

Cycle check: acyclic.
Feature boundaries: tickets stores depend on notifications state only through `arrivals` and `arrived`, and notifications never import tickets.
