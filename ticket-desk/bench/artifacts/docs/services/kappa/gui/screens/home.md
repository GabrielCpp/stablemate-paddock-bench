---
type: screen
slug: home
title: Home
---
# Home

- route: home
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer reaches Home
- params:
  - none
- code: `repo://kappa/lib/features/home/screens/home_screen.dart::HomeScreen` @e9834e19fafa

Home is the first tab of the [main shell](../../concepts/main-shell.md) and the screen a
signed-in customer lands on. It reads `GET /v1/home` once on arrival, again on pull-to-refresh,
and again whenever the [notification poll](../../concepts/notification-polling.md) sees a new
notification. It shows a greeting with the customer's display name, three count cards, the
customer's open tickets as [ticket cards](../../concepts/ticket-card.md), and the newest help
articles.

Each count card opens the matching tab. A ticket card opens [Ticket](ticket-detail.md). An
article opens [Article](article.md). The settings button opens [Settings](settings.md).

While the first load runs, the screen draws three grey placeholder cards that a screen reader
does not see. A failed load shows "Could not load: <reason>" with a Retry button.

## Components

### settings-button

- role: button
- name: Settings
- verify: visible(locator="#settings-button")
- code: `repo://kappa/lib/core/config/app_router.dart::AppRouter` @8ed26205d581
- leads-to: [Settings](settings.md)

### greeting

- role: heading
- name: Hello, Dana Customer
- verify: visible(locator="#greeting", text="Hello, Dana Customer")
- code: `repo://kappa/lib/state/home/home_view_model.dart::HomeViewModel` @d99f6706053c

### open-tickets-card

- role: button
- name: `Open tickets: {count}`
- verify: visible(locator="#open-tickets-card")
- code: `repo://kappa/lib/l10n/app_en.arb` @c54422ffcc7a
- leads-to: [My tickets](ticket-list.md)

### unread-card

- role: button
- name: `Unread: {count}`
- verify: visible(locator="#unread-card")
- code: `repo://kappa/lib/state/notifications/notifications_store.dart::NotificationsStore` @8fff4f4fdbe5
- leads-to: [Inbox](inbox.md)

### devices-card

- role: button
- name: My devices: 3
- verify: visible(locator="#devices-card", text="My devices: 3")
- code: `repo://kappa/lib/core/config/context_extensions.dart::BuildContextX` @a066a2e282b1
- leads-to: [My devices](devices.md)

### newest-articles-heading

- role: heading
- name: New in the help centre
- verify: visible(locator="#newest-articles-heading")
- code: `repo://kappa/lib/core/theme/design_system.dart` @63be3be14978

### newest-article

- role: button
- name: Request access to a shared folder
- verify: visible(locator="#newest-article")
- code: `repo://kappa/lib/core/theme/app_theme.dart::AppTheme` @eca1cdc4e0d1
- leads-to: [Article](article.md)

### tickets-tab

- role: tab
- name: Tickets Tab 2 of 5
- verify: visible(locator="#tickets-tab")
- code: `repo://kappa/lib/features/shell/screens/main_shell.dart::MainShell` @8e8fb818f5a8
- leads-to: [My tickets](ticket-list.md)

### help-tab

- role: tab
- name: Help Tab 3 of 5
- verify: visible(locator="#help-tab")
- code: `repo://kappa/lib/core/theme/app_colors.dart` @a885a29a054f
- leads-to: [Help centre](help.md)

### devices-tab

- role: tab
- name: Devices Tab 4 of 5
- verify: visible(locator="#devices-tab")
- code: `repo://kappa/lib/core/theme/app_spacing.dart::AppSpacing` @5ba10b544e34
- leads-to: [My devices](devices.md)

### inbox-tab

- role: tab
- name: Inbox Tab 5 of 5
- verify: visible(locator="#inbox-tab")
- code: `repo://kappa/lib/state/shell/shell_view_model.dart::ShellViewModel` @4b5dc08bfa08
- leads-to: [Inbox](inbox.md)

## Screen states

### loaded

- fixture: signed-in-customer
- shows:
  - [Settings button](#settings-button)
- code: `repo://kappa/lib/core/widgets/screen.dart::AsyncScreen` @d94b7658e175

Home keeps its scroll position while another screen sits over it. Back from an article near
the bottom, the greeting and the count cards sit above the visible part, so the loaded look
names only what shows at any scroll position: the settings button, which only Home carries.

## Interactions

### open-settings

- on: [Settings button](#settings-button)
- trigger: click
- role: button
- name: Settings
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - opens Settings over the shell
- verify: visible(locator="settings.md#notifications-heading")
- code: `repo://kappa/lib/core/theme/app_radius.dart::AppRadius` @619aeba33b71

### open-the-tickets-tab

- on: [Tickets tab](#tickets-tab)
- trigger: click
- role: tab
- name: Tickets Tab 2 of 5
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows the customer's ticket list
- verify: visible(locator="ticket-list.md#new-ticket-button")
- code: `repo://kappa/lib/core/config/provider_retry.dart::noAutomaticRetry` @73c48054c1de

### open-the-help-tab

- on: [Help tab](#help-tab)
- trigger: click
- role: tab
- name: Help Tab 3 of 5
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows the help centre with its search field
- verify: visible(locator="help.md#search-field")
- code: `repo://kappa/lib/core/theme/app_durations.dart::AppDurations` @42ed9de18e58

### open-the-devices-tab

- on: [Devices tab](#devices-tab)
- trigger: click
- role: tab
- name: Devices Tab 4 of 5
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows the customer's devices
- verify: visible(locator="devices.md#thinkbook-card")
- code: `repo://kappa/lib/state/notifications/notification_banner_view_model.dart::NotificationBannerViewModel` @36791ea8e092

### open-the-inbox-tab

- on: [Inbox tab](#inbox-tab)
- trigger: click
- role: tab
- name: Inbox Tab 5 of 5
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - shows the inbox
- verify: visible(locator="inbox.md#inbox-title")
- code: `repo://kappa/lib/state/notifications/notifications_state.dart::NotificationsState` @bf331ad235a1

### open-the-newest-article

- on: [Newest article](#newest-article)
- trigger: click
- role: button
- name: Request access to a shared folder
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - opens the article with its title as the heading
- verify: visible(locator="article.md#article-heading", text="Request access to a shared folder")
- code: `repo://kappa/lib/core/widgets/article_tile.dart::ArticleTile` @6c8eefcb2268

### tap-the-devices-card

- on: [Devices card](#devices-card)
- trigger: click
- role: button
- name: My devices: 3
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - switches to the devices tab
- verify: visible(locator="devices.md#pixel-card")
- code: `repo://kappa/lib/features/notifications/widgets/notification_banner_host.dart::NotificationBannerHost` @31f6bc4279e8

## Passages

### to-my-tickets

- from: [Loaded](#loaded)
- steps:
  - [Open the tickets tab](#open-the-tickets-tab)
- to: [Loaded](ticket-list.md#loaded)

### to-the-help-centre

- from: [Loaded](#loaded)
- steps:
  - [Open the help tab](#open-the-help-tab)
- to: [Loaded](help.md#loaded)

### to-my-devices

- from: [Loaded](#loaded)
- steps:
  - [Open the devices tab](#open-the-devices-tab)
- to: [Loaded](devices.md#loaded)

### to-the-newest-article

- from: [Loaded](#loaded)
- steps:
  - [Open the newest article](#open-the-newest-article)
- to: [Loaded](article.md#loaded)

### to-the-inbox

- from: [Loaded](#loaded)
- steps:
  - [Open the inbox tab](#open-the-inbox-tab)
- to: [Empty](inbox.md#empty)
- code: `repo://kappa/lib/features/notifications/widgets/widgets.dart` @38feeea99d28

### to-settings

- from: [Loaded](#loaded)
- steps:
  - [Open settings](#open-settings)
- to: [Loaded](settings.md#loaded)
