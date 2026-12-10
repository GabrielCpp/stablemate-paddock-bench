story: none
date: 2026-11-19
elements: AssetRecord, CreateAsset
sources: asset/app/commands.go::NewRootCmd, asset/app/seed.go::Container.Seed, asset/domain/warranty.go::WarrantyExpiring

The service's program serves the gRPC calls and also carries operator commands run inside its container: `seed` writes the twelve sample assets from the shared seed data once, `list` and `get` print assets as JSON, and `warranty-expiring` prints the assets whose warranty ends within a window. None of them is reached by a user of the service, and each reads the whole store, which other plays share. The book plays the gRPC calls only, names these commands in the sources of the asset record and of the calls the `serve` command starts, and keeps no seeded asset in its model: every play makes the assets it reads.
