# Phase 2B.3B asset preservation and recovery report

**30 December 2026 · Verified locally on Windows · No independent off-device copy confirmed**

Both recovery drills passed. The standalone restore opened in Blender 5.3.1 with no unpacked dependencies. The Git-enabled restore reproduced the source revision and working files. Both paths used new directories. No approved master, application file, Git history or existing handoff was changed. No OneDrive transfer was initiated.

[Operating guide](../../../ASSET_MANAGEMENT.md) · [Full inventory and licenses](manifest.json) · [Package hashes](package-SHA256SUMS.txt) · [Single-location files](single-locations.csv) · [Historical paths](historical-paths.csv) · [Blender evidence](scene-check.json)

## Recovery package

| Item | Recorded value |
| --- | --- |
| Version folder | `%USERPROFILE%\WinterCafe-Preservation\WinterCafe-2B.3B-20261230T080943Z-315dad70-7129df` |
| Captured | 2026-12-30 08:09:43 UTC |
| Full package, five files | **1,412,201,603 bytes** |
| `assets.zip` | **1,411,907,113 bytes**, 534 payload files plus embedded manifest |
| Unpacked project | 1,411,551,502 logical bytes |
| ZIP SHA-256 | `cf264a72934420d2422cb5e706b546d9c23c204e89bd4f7c3b0456b6cb118a50` |
| Manifest SHA-256 | `8806e45384243a7b760cab0629064865bb53d692cc85b8b1555a0b0f008455da` |
| Bootstrap `preserve.py` SHA-256 | `d8f6ba1b55cfa1129ba26c7304745700c00d36aad585c809261e296270cf1746` |
| Source | `main` at `315dad707c2622368b530425444e0284ea5d1824` plus working changes |
| Artistic baseline | `2B.3B.1` in Blender 5.3.1, Blender build `6dba84d904e6` |
| Local tools | Python 3.13.13, Git 2.56.1.windows.2, Node v26.15.1 and npm 11.21.3 |

The ZIP stores the complete selected working files, including both original handoff archives. The accompanying guide, bootstrap, manifest and receipt allow recovery without a working checkout. The in-archive and standalone manifests are byte-identical. The copies of the manifest and receipt here belong to the external package. This report and the drill results were recorded afterward.

## What was at risk

The snapshot contains **1,221,783,196 bytes of ignored, untracked or modified working files**. Git alone would miss both packed editions and the 3A rollback, as well as the handoffs, imported model and source maps. All 265 currently tracked paths were included. The four locally modified files were `README.md`, `VERIFICATION.md`, `WinterCafe/DESIGN.md` and `WinterCafe/PROGRESS.md`.

| Git state before capture | Files | Bytes | One matching path only | Bytes at one path |
| --- | ---: | ---: | ---: | ---: |
| Tracked, clean | 261 | 189,768,306 | 188 | 177,318,718 |
| Tracked, modified | 4 | 74,164 | 4 | 74,164 |
| Untracked | 110 | 177,081,309 | 7 | 57,151 |
| Ignored | 159 | 1,044,627,723 | 46 | 685,200,248 |
| **Total** | **534** | **1,411,551,502** | **245** | **862,650,281** |

[Every single-location file](single-locations.csv) is listed by path, hash, size, origin and Git status. The comparison counted matching bytes across selected files and all 157 entries in the two handoffs before creating the new package. It excludes Git internals, temporaries, packed subresources and any unverified laptop, cloud or external drive copies. Several matching paths on one computer can still fail together.

The highest-risk ignored files were the distinct 59,136,002-byte `Winter-Cafe-2B3A.blend1` and the complete 3A and 3B handoff ZIPs. Older captures, support records, rail tests and two study swatches were also unique. The 3B master had two matching occurrences, the live file and the 3B handoff member. The 3A master had three, the live file and one member in each handoff. Every handoff member matched the current corresponding file, 55 in 3A and 102 in 3B.

## Storage by recovery priority

| Priority | Files | Logical bytes | Treatment |
| --- | ---: | ---: | --- |
| Irreplaceable or preserve exact bytes | 179 | 882,188,096 | Approved work, rollback, provenance, source, release records, audits and historic packages |
| Reproducible at significant cost | 212 | 513,768,531 | Recovered scenes, photographic inputs, generated plates, renders and model exports |
| Easily regenerated | 143 | 15,594,875 | Diagnostics, export metadata and secondary source copies |
| Temporary, excluded | 51 | 20,139,304 | Scratch proofs and extracts, logs, build and test outputs |

The first tier intentionally protects release bytes even when similar content could be rebuilt. All three retained tiers are included. Temporary totals comprise 25 scratch items at 13,878,292 bytes, 14 logs at 46,791 bytes and 12 build or test products at 6,214,221 bytes. Credentials, unrelated files, dependency trees, Python environments, Git data and driver caches were excluded from storage totals. The selection covered visible and hidden project areas, including the ignored recovery subtree.

## Storage by file category

| Category | Files | Logical bytes |
| --- | ---: | ---: |
| Approved Blender masters | 2 | 161,820,008 |
| Blender rollback copies | 1 | 59,136,002 |
| Recovered Blender scenes, including repeated copies | 4 | 94,356,148 |
| Handoff archives | 2 | 584,345,690 |
| Downloaded textures | 20 | 71,423,459 |
| Museum prints | 2 | 302,630 |
| Imported glTF and binary | 2 | 47,612 |
| Generated surface plates | 4 | 3,579,758 |
| Standalone historical bake images present | 0 | 0 |
| GLB exports | 3 | 17,846,696 |
| Material library source files | 5 | 49,672 |
| Camera records and landmark configurations | 13 | 74,821 |
| Licensing and provenance | 13 | 150,833 |
| Scene validation records | 16 | 24,577 |
| Reference renders and captures | 175 | 326,095,920 |
| Reference swatches | 2 | 30,282 |
| Audit PDFs | 6 | 75,802,928 |
| Other authored assets | 2 | 11,804 |
| Project source and documentation | 117 | 741,479 |
| Reconstruction source snapshot | 57 | 296,476 |
| Other diagnostics and exports | 88 | 15,414,707 |
| **Total** | **534** | **1,411,551,502** |

Each selected file counts once by path. Archives include copies of existing files. Scene-embedded materials and textures count toward their containers. The restored 3B master contains 180 materials. The optimized browser GLB contains 34 embedded images. The two reconstructed 2B.1 GLBs account for the other two GLB paths. The source recovery folder retains both the generated and baseline copies of the reconstructed 2B.1 data.

## Provenance and dependencies

- The [manifest](manifest.json) maps input hashes to 28 source records. Twenty-two entries are Poly Haven CC0 files, two are public-domain Claude Monet prints provided under the Art Institute of Chicago open-access terms and four are original project plates. The source manifest contains the provider URLs, authors, attribution terms and project rights. The model includes the glTF, binary and three verified texture sidecars.
- The two small local swatches and provider search metadata have no verified reuse grants in this inventory. Retain them as private references only. The two swatches are outside the approved build inputs.
- The preserved project includes the runtime attribution notice, procedural material source, 3A and 3B generation scripts, camera JSON, references and existing technical audits. No external Blender library or live download was needed to open 3B.
- The source tree holds working files. Git object history, credentials, installed software, dependencies, fonts and device-specific caches are outside the package. A trusted Git copy is needed to recover history. The standalone package can restore and validate the artwork without those Git objects.

## Historical gaps

[The historical comparison](historical-paths.csv) reports all 67 baseline records plus the 2B.2 source, scene and bake paths.

- **Original 2B.1.** Of 67 paths, 37 matched exactly, 16 text records matched after changing line endings in memory and 14 were absent. Nine originally had CRLF and seven had LF. No working file was normalized. The missing paths are the same seven filenames in `blender/generated/` and `blender/baselines/phase2b1/`, totaling 39,238,478 recorded bytes across both locations. All fourteen reconstruction counterparts under `.local/recover/` differ from the historical digests. They are preserved with their recovery evidence.
- **Original 2B.2.** The original `fireplace-authored.blend` and `fireplace-runtime.blend` under `blender/authored/phase2b2/` are missing. The reconstruction appears at two preserved paths with identical bytes. All eight downloaded bark and timber maps were found with exact source hashes under `.local/recover/blender/authored/phase2b2/sources/`.
- **Bake history.** The 34 missing loose PNGs total 23,086,299 recorded bytes, comprising 33 surface maps and one contact occlusion bake. The earlier 27,738,296-byte pre-optimization GLB was superseded at its output path by the 4,845,056-byte optimized GLB. Embedded optimized derivatives cannot establish the exact original bake bytes.
- **External reference.** The original entrance illustration is referenced in the project conversation. No standalone source image was identified in the local project. The floor plan, reference captures and camera comparisons are preserved. Copies of old temporary rebuilds and dependency caches were not required to open the packed edition.

These gaps do not block the verified 3B restore. If older originals turn up on the laptop, preserve them as a distinct historical acquisition and compare against the recorded hashes. Do not replace the approved reconstruction paths.

## Disaster recovery results

| Check | Observed result |
| --- | --- |
| Independent package verification | All four receipt hashes, the pinned ZIP digest, exact member list, byte counts, manifest equality and all 534 member SHA-256 values passed |
| Standalone restore | New `%TEMP%\wc-dr-fc41c2e8a4`, 534 files, no Git directory. Every file matched before and after Blender, including ignored and hidden paths. |
| 3B source verification | All 34 pinned files matched, comprising 22 inherited inputs and 12 new inputs. The imported model resolved all four sidecars. |
| Blender reopen | Factory startup, automatic script execution disabled. Opened both restored editions. All 27 fields of the recorded validation matched. |
| Textures and dependencies | All 46 packed image blocks decoded, including 26 path-backed and 20 internal blocks. They contain 45 distinct payload hashes. Zero unpacked paths and zero linked libraries. |
| Cameras | A–F projection and transform tests passed. Maximum world-matrix element error 1.9371509552 × 10⁻⁷ against a 10⁻⁶ limit. Seven inherited cameras including Detail and six additional study cameras. Camera A opened at 1920 × 1080. |
| Geometry and rig | 6,575 protected meshes, 137 authored meshes, 2,647,846 placed triangles, 1,321 books, 104 active lights. Fixed geometry, authored geometry, placement, seating contacts, camera and lighting records matched. |
| Git-enabled restore | New `%TEMP%\wc-dr-fc41c2e8a4-git`, all 534 paths identical, expected HEAD and working changes, no deleted tracked paths. The new clone points at the local source. |
| Failure handling | A repeat restore to the occupied standalone directory was rejected. Seven synthetic safety tests also passed, including archive corruption, a bad independent digest, changed file content, unsafe paths and protecting edits. |

[Blender evidence](scene-check.json) records each packed image digest and dimensions, the complete geometry signatures and the camera errors. The script matched the prior geometry reconstruction record. This drill opened and validated saved scenes. It did not rerender, rerun artistic generation, alter the browser application or certify GPU pixel equivalence.

Both temporary drill roots were left separate from the project. They used 1,411,551,502 and 1,612,811,834 logical bytes respectively, including the second copy’s local Git history. Neither should serve as the durable backup.

## Outstanding protection

The desktop working tree is under the detected `%USERPROFILE%\OneDrive\Desktop`. The new vault is outside that tree and OneDrive, on the same local drive. A disk failure could still remove the new package. The proposed exchange path is `%OneDrive%\WinterCafe-Assets\Milestones\<version>`. No cloud folder or remote copy was created by this workflow. Cloud availability, the laptop environment, free cloud quota and any pre-existing remote files remain unverified.

Follow the [computer-switching instructions](../../../ASSET_MANAGEMENT.md) to copy a completed version when authorized, verify its independent hash on the other computer and repeat the restore there. Retain an offline or independently protected copy as well. The package is unencrypted. Protect the checksum record and the private project data separately.
