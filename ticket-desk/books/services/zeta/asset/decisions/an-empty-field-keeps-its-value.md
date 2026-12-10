story: none
date: 2026-11-19
elements: UpdateAsset, RetireAsset
sources: asset/service/service.go::Service.Update, asset/service/service.go::Service.Retire

An edit names only what it corrects. A model, serial, place or notes sent empty, and a warranty end left out, keep their stored value, so an edit cannot clear a field. The tag, the kind and the purchase date never change after the asset is created. A retired asset is final and refuses every edit.

Retiring writes its reason over the notes, and a retirement with no reason keeps them. It lets the holder go and works from any status but retired.
