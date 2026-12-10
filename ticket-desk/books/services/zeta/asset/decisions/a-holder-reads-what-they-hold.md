story: none
date: 2026-11-19
elements: GetAsset, ListMyAssets
sources: asset/service/service.go::Service.Get, asset/service/service.go::Service.Mine, asset/domain/asset.go::Asset.HeldBy

A customer sees the equipment they hold and nothing else. Reading an asset by id works for staff and for its holder; anyone else hears "you cannot read asset ...". The service looks the asset up first, so an id nobody issued is "not found" for everyone.

Every signed-in caller, staff or not, lists what they hold. An asset in repair keeps its holder, so it stays on that person's list while it is at the bench. Retiring or taking an asset back lets the holder go, and the asset leaves the list and becomes unreadable to them.
