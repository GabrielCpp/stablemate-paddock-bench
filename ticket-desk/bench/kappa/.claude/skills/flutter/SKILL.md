---
name: flutter
description: "Flutter App — Flutter Root. Applies to app/**."
applyTo: 'app/**'
tags: [flutter, mobile, standards, entrypoint]
---

# Flutter App — Flutter Root

This is the root Flutter instruction. Load this first for any work under `app/`, then load the next-level instruction files that match the files you will touch.

## Next-Level Instructions

- Architecture and screen/view-model contract: [flutter-architecture](../flutter-architecture/SKILL.md)
- Riverpod state management: [flutter-state](../flutter-state/SKILL.md)
- API client and network layer: [flutter-api](../flutter-api/SKILL.md)
- Data and Freezed syntax: [flutter-data](../flutter-data/SKILL.md)
- Generated API types vs local models: [flutter-models](../flutter-models/SKILL.md)
- Forms and validation: [flutter-forms](../flutter-forms/SKILL.md)
- Navigation and routes: [flutter-navigation](../flutter-navigation/SKILL.md)
- Theme and design tokens: [flutter-theme](../flutter-theme/SKILL.md)
- UI components and design system: [flutter-ui](../flutter-ui/SKILL.md)
- Testing: [flutter-testing](../flutter-testing/SKILL.md)

## Level-3 Examples


## Core Rules

- Follow the dash-only skill hierarchy from the central agents library. Do not introduce dotted skill IDs; generated skill names must remain valid kebab-case.
- `flutter.md` defines the Flutter hierarchy and conflict policy. `flutter-architecture.md` is canonical for screens, screen view models, Freezed `*ViewState`, Riverpod annotations, private provider getters, `Screen<VM, State>`, `AsyncScreen<VM, State>`, code generation, and view-model dependency graph updates.
- When a rule appears to conflict, the more specific skill file wins within its domain. If a prompt conflicts with an instruction file, update the prompt or follow the instruction file.
- Run `cd app && make generate` after Riverpod or Freezed changes.
- Run focused analysis on touched files, `cd app && make test`, and full `cd app && make analyze`; report known unrelated full-analyze failures instead of hiding them.

