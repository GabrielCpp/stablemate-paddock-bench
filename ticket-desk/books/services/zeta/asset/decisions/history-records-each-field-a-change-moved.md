story: none
date: 2026-11-19
elements: ListAssetHistory, HistoryRecord, UpdateAsset, AssignAsset
sources: asset/service/service.go::Service.change, internal/changes/changes.go::Diff, internal/store/fields.go::IsKeyField

Every change goes through one path. The service compares the stored asset before and after the change, field by field, and writes one history entry per field that moved, with the old and the new text, the staff member who made it and the ticket a repair call named. Index keys, the version, the last actor and the update time are left out of the comparison. The fields are compared in the order of their names, and the history is read newest first, so within one change the entries come in reverse order of their names.

A change that moves nothing writes nothing: sending the values an asset already has, or assigning an asset to the person who already holds it, answers the asset as it was and keeps its update time. Creating an asset writes no entry.
