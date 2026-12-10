---
type: screen
slug: article
title: Article
---
# Article

- route: article
- requires:
  - [Signed-in customer](../../fixtures/signed-in-customer.md) — only a signed-in customer reads an article
- params:
  - id — the article id, from the tile that opened the screen
- code: `repo://kappa/lib/features/help/screens/article_screen.dart::ArticleScreen` @2b06a8c521d5

One help article, read with `GET /v1/articles/{id}`. It opens from [Help centre](help.md), from
the newest articles on [Home](home.md) and from the suggestions on [New ticket](new-ticket.md).
The screen shows the title as a heading, the body as selectable text, "<n> found this helpful"
and the question "Was this article helpful?" with a Yes and a No button.

A tap on Yes or No sends `POST /v1/articles/{id}:rate` with `helpful` true or false. The screen
shows no busy sign while the rating is in flight. Once the gateway answers, its answer replaces
the article, so the count shows the gateway's new figure, and both buttons go inert for as long
as the screen stays open. A snackbar then says "Thanks for the feedback." for a few seconds.
Opening the article again offers both buttons again. A refused rating shows "Something went
wrong: <reason>" and leaves the buttons usable.

On the book's stack the walk sees no thanks note after the tap. The device view hierarchy does
not report whether a button is inert, so the walk checks only that the customer stays on the
article after rating it, and that the article opened again reads its count from the gateway.

## Components

### article-heading

- role: heading
- name: `{title}`
- verify: visible(locator="#article-heading")

### helpful-count

- role: status
- name: `{count} found this helpful`
- verify: visible(locator="#helpful-count")

### helpful-question

- role: status
- name: Was this article helpful?
- verify: visible(locator="#helpful-question")

### yes-button

- role: button
- name: Yes
- verify: visible(locator="#yes-button")

The button stays usable until the customer rates the article in this visit.

### no-button

- role: button
- name: No
- verify: visible(locator="#no-button")

### article-back-button

- role: button
- name: Back
- verify: visible(locator="#article-back-button")

### thanks-note

- role: status
- name: Thanks for the feedback.
- verify: hidden(locator="#thanks-note")

No thanks shows before the customer rates.

## Screen states

### loaded

- fixture: signed-in-customer
- shows:
  - [Helpful question](#helpful-question)
  - [Yes button](#yes-button)
  - [No button](#no-button)
  - [Article back button](#article-back-button)
- code: `repo://kappa/lib/state/help/article_view_model.dart::ArticleViewModel` @68c7b35d3839

The article settles in this one look, before and after a rating in this visit.

## Interactions

### rate-it-helpful

- on: [Yes button](#yes-button)
- trigger: click
- role: button
- name: Yes
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - keeps the customer on the article while the rating goes to the gateway
- verify: visible(locator="#helpful-question", text="Was this article helpful?")

### leave-the-article

- on: [Article back button](#article-back-button)
- trigger: click
- role: button
- name: Back
- keyboard: none, because the phone app is driven by touch and screen-reader gestures
- does:
  - returns to the screen the article opened from
- verify: hidden(locator="#helpful-question")

## Passages

### rate-the-article-helpful

- from: [Loaded](#loaded)
- steps:
  - [Rate it helpful](#rate-it-helpful)
- to: [Loaded](#loaded)

### back-to-home

- from: [Loaded](#loaded)
- steps:
  - [Leave the article](#leave-the-article)
- to: [Loaded](home.md#loaded)
