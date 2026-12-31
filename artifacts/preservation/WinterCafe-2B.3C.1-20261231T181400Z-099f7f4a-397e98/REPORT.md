# Phase 2B.3C asset preservation and recovery report

**31 December 2026 · Standalone recovery verified locally on Windows · Off-device copy pending**

The five-file package passed the handoff backup check. A separate restore used its own bootstrap script after comparison with the trusted checkout. The verifier checked the external components, embedded index and all 666 payloads against the manifest. Blender then opened the restored scenes in background mode from the isolated tree. No OneDrive publication or Git push took place.

[Operating guide](../../../ASSET_MANAGEMENT.md) · [Inventory and credits](manifest.json) · [Independent checksums](package-SHA256SUMS.txt) · [Restored scene record](scene-check.json) · [Visual index](../../../PHASE2B3C.md)

## Recovery package

| Item | Recorded value |
| --- | --- |
| Local folder | %USERPROFILE%\WinterCafe-Preservation\WinterCafe-2B.3C.1-20261231T181400Z-099f7f4a-397e98 |
| Snapshot | 2026-12-31T18:14:00+00:00 |
| Full package | 1,855,893,881 bytes across five files |
| assets.zip | 1,855,539,581 bytes with 666 project files and one embedded manifest |
| Extracted files | 1,855,103,939 logical bytes |
| Archive SHA-256 | bac84daf2a4282eeb926939d43d79e369e1d33ed889d63e2d3edf4a0c45c6e06 |
| Manifest SHA-256 | ed21200e2d1877b56257afd7c4588594ec4044b7813591a3b9d608cf1e3da440 |
| Verifier SHA-256 | 0d8afa07300d9e63e0963284c469de577fa3c7171eb8f82e229ed99271a982b9 |
| Source HEAD | 099f7f4af0bf56813ac51078b6e942c368416e99 on main with local 3C changes included |

## What the restore established

- The master SHA-256, all ten new plate hashes, camera transforms, assigned materials, geometry and packed data matched the working edition. Blender 5.3.1 decoded 56 packed file images in 3C with zero unpacked dependencies. The earlier check decoded 46 in 3B and checked its 3A source.
- The bar has 319 placements using 48 distinct meshes. The reconstructed view records and 67 contact samples matched. No manual repair was needed.
- The package contains source, ignored assets, archived handoffs, historical masters, release evidence, stills, audit and documentation. Six prior recovery records under artifacts/preservation remain in Git separately. This later verification receipt also lives outside the sealed archive.
- Git metadata, dependencies, caches, programs, system fonts and device drivers are outside the snapshot. Use the matching source history for further development. Keep the 3B and historical packages intact.
- The local transfer profile had no accepted or visible shared parent. The dry run stopped on uncommitted changes. Review the matching Git revision and confirm the exchange state on both computers before sending. No second-machine test or independent off-device recovery has been performed.
