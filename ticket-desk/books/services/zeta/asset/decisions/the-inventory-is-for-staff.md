story: none
date: 2026-11-19
elements: CreateAsset, UpdateAsset, RetireAsset, ListAssets, SearchAssets, AssignAsset, UnassignAsset, MarkInRepair, MarkRepaired, ListAssetHistory
sources: asset/service/service.go::Service.staff, asset/service/service.go::Service.change

The inventory belongs to the IT team. Every call that adds, changes, lists, searches or reads the history of assets asks the user service who the caller is, and turns a customer away with "this action is for agents". An agent and an admin are both staff, and a service token counts as staff too. The check comes first in every change, before the service looks for the asset, so a customer learns nothing about which ids exist.

Assigning is the one exception to that order. The service checks that a holder was named, and asks the user service for that person, before it looks at the caller. A customer who names nobody hears "holder_id is required", and one who names a stranger hears the user service's "user ... not found".
