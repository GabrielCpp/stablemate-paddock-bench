story: none
date: 2026-11-19
elements: MarkInRepair, MarkRepaired, AssetRecord
sources: asset/service/service.go::Service.MarkInRepair, asset/service/service.go::Service.MarkRepaired, asset/domain/asset.go::CanAssign

A laptop at the repair bench still belongs to the person who uses it. Sending an asset to repair moves only its status, from in stock or assigned, and keeps the holder. Bringing it back returns it to that holder as assigned, or to stock when nobody holds it. While it is in repair it cannot be handed to someone else or taken back into stock. A retired asset cannot go to repair.

The ticket a repair call names is written on the history only; the service asks the ticket service nothing about it.
