story: none
date: 2026-11-19
elements: CreateAsset, AssetRecord
sources: asset/service/service.go::Service.Create, asset/store/store.go::Store.Create, asset/domain/asset.go::TagLockPK

The tag is the label on the sticker, and tickets and searches name an asset by it. The service trims it and locks it in capitals beside the asset in one transaction, so no two assets carry one tag in any case. A new asset needs a tag and one of the five kinds; its model, notes and place hold at most 500 bytes each. Its id comes from a counter, `AS-<n>`, and it starts in stock, held by nobody.
