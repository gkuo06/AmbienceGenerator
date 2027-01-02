# Winter Café asset management

**Start a new revision with Save As. Keep all protected masters, their inputs and each completed backup unchanged.** A checkout at the recorded commit alone cannot recreate this milestone. The first preservation package contains the working files of 2B.3B.1, including the uncommitted 3A and 3B work, the earlier handoffs and the ignored assets.

Use one computer at a time for authoring. Each computer should have an independent local workspace and a local package vault. Use Git for source history. Use a verified package for the matching asset and working-file snapshot. Keep a second, independently verified copy off the authoring computer, plus a disconnected or separately protected copy for recovery from account loss or synchronized damage.

## Phase 2B.3G.1 · West working edition

Use `blender/authored/phase2b3g1/r2/West-Counter-G1-r2.blend` and its adjacent `selection.json`. Retain the first study one level above, which lacks an unreferenced image. The [catalog](scripts/handoff/approved.json) pins all four files. The r2 file includes all 56 source images. The selection record links the 3C hash, the new working file, the offline triangle inventory and the scan derivative. Use a new folder for any further resave. Do not regenerate pinned files in place.

Git carries the [workflow](blender/phase2b3g1/README.md), [provenance](blender/phase2b3g1/provenance.json), [release files](public/assets/west/v1) and [review](PHASE2B3G1.md). The compact and full browser maps, GLB and [edition record](public/assets/west/v1/edition.json) are distinct from the protected Blender sources. Raw timing, exploratory builds and proof images stay in independent local evidence storage. Only the audit and concise JSON accompany the source. Keep the historical evidence directories intact.

## Phase 2B.3F · Browser derivatives

The [entry edition](public/assets/hearth/phase2b3f/v1/edition.json) records input and output SHA-256 for a wide 3E Camera A browser capture and five compact WebP textures. Keep the capture in [the preflight evidence](artifacts/phase2b3f/preflight/wide.png). The plates derive from existing 3D.1 and 3E WebP files under their existing licenses. [Reproduction and checks](blender/phase2b3f/README.md) cover the graphics release. These small public assets, records and utilities belong in Git. The existing handoff catalog still protects the same r2 master and source inputs. This phase adds no external asset or new ignored artistic edition. Do not synchronize the active development folder, test outputs or Git metadata.

## Phase 2B.3E · Protected reference and playable materials

The [new pinned edition](blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend) is a separate 110,515,816-byte derivative of 3C. It retains all 56 packed images, including the unused datablock that Blender otherwise prunes on save. The [edition record](artifacts/phase2b3e/reference/edition.json) identifies the verified bytes and physical offsets. The [first-save record](artifacts/phase2b3e/edition/edition.json) describes an incomplete draft kept separately in local scratch. It is outside the protected work set. Never substitute that draft for r2.

Keep the 3A walnut source, 3B merino design, earlier 3D.1 derivatives and all previous masters. The [release manifest](artifacts/phase2b3e/release.json) covers origins, licensing, checksums, mesh counts and the 3E derivative group. The browser loads only versioned assets under `public` and local code. No new encoder, Blender scene or Cycles image belongs in the browser build. [Reproduce or verify the study](blender/phase2b3e/README.md). Existing milestone packages remain independent of the exchange.

## Phase 2B.3D.1 · Shared browser resources

The [derived release](artifacts/phase2b3d1/release.json) depends on the existing 3C master, corrected 3D v2 assets, seven texture inputs and the already pinned 3A landscape. Its new GLBs, lightmaps, WebP alternatives and KTX2 files live in `public/assets/hearth/phase2b3d1/v1/` with Git source. The original contact mask remains at its v2 URL. No new protected Blender master, untracked artistic dependency or exchange rule is required. Keep the development encoder and its comparison variants outside the checkout. [Rebuild and verify](blender/phase2b3d1/README.md).

## Phase 2B.3D · Derived browser study

The active B and C models use [v2](public/assets/hearth/phase2b3d/v2/inventory.json). Keep [Hearth-study-v2.blend](blender/authored/phase2b3d/Hearth-study-v2.blend) and its [opening record](artifacts/phase2b3d/v2/working-edition.json) alongside v1. Both packed studies are required by the existing inventory rules.

Keep [Hearth-study-v1.blend](blender/authored/phase2b3d/Hearth-study-v1.blend) as a separate packed working edition. It has two meshes, UV0, UV1 and the baked data for the right chair and adjacent bay. Its [opening record](artifacts/phase2b3d/working-edition.json) records the file hash and source. Verify with the [study procedure](blender/phase2b3d/README.md) before authoring. Use Save As under a fresh name for edits.

The existing ignored `blender/authored/` rule includes this working edition as required. The protected 3C, 3B, 3A and historical pins remain unchanged. The [seven plate checksums](public/assets/hearth/phase2b3d/v1/inventory.json) already match the existing catalog. Git carries `blender/phase2b3d/`, the evidence, [credits](blender/phase2b3d/SOURCES.md), the GLB, light and contact maps and their inventory. Keep development and high-resolution inputs out of `public/`.

The study did not publish a handoff or replace a milestone backup. The earlier full backups predate the experiment. For recovery, retain the new Git files and the packed study together. A clean clone with restored 3C inputs can also regenerate the derivative. Preserve the first file's hash independently of any regenerated Blender container.

## Phase 2B.3C.1 · Espresso edition

Preserve [the 3C master](blender/authored/phase2b3c/Winter-Cafe-2B3C.blend), all ten files in `blender/source-assets/phase2b3c/` and the full earlier inventory. The [source manifest](artifacts/phase2b3c/asset-manifest.v1.json) records the artwork and credits. The 3C scene has 56 packed image blocks including the ten new raster plates. Preserve the exact master SHA-256 `191e04bcbd71febfe1d084bd5e4073c6ab5893034cfa75914cecd3b678f9d085`. A rebuild can reproduce geometry yet have different serialized bytes.

The [new guide](blender/phase2b3c/README.md) covers the build and verification. The deep check reopens the earlier editions and compares 3C against 3B. For an older package use the verifier from that release. A 3B-only package cannot supply the later artwork. The new milestone uses the existing five-file backup format, with the espresso checks recorded under `scene.espresso`. Keep the package SHA-256 receipt outside its archive. A local backup still needs a separate off-device copy.

## Daily handoffs and complete backups

Use [HANDOFF.md](HANDOFF.md) for the incremental desktop and laptop workflow. Each computer has its own checkout outside OneDrive, normally at `C:\Development\ambienceGenerator`. Keep Git history on GitHub. Keep Blender files in the local checkout and close Blender before switching. Never put a live checkout, Git metadata, linked worktree or live Blender project under a sync provider.

- `npm.cmd run handoff:doctor` locates the current checkout, accounts and runtimes. Initialization stores paths and inventory preferences outside Git. Review them before the first send.
- `npm.cmd run handoff:status` compares the accepted and incoming manifests with local artwork. Use `npm.cmd run handoff:send -- --dry-run` and `npm.cmd run handoff:receive -- --dry-run` to preview a switch. Only reviewed Git-ignored artwork belongs in the incremental exchange. A local send cannot certify cloud delivery.
- `npm.cmd run handoff:verify -- --deep` runs the release checks, including the approved Blender masters. Two tracked camera exports have explicit Git line endings to preserve the original Blender checksums.
- `npm.cmd run handoff:backup` creates and verifies a new full package locally. Add `-- --to-milestones` to copy that completed version to the configured Milestones directory. This is a separate five-file snapshot. Retain the independent digest and test an isolated restore using the commands below.

Stage 3 recovered the historical originals, including both sets of seven 2B.1 files, the original fireplace scenes, material sources and 34 loose bakes. Keep those originals distinct from `.local/recover` and the recovered 2B.2 edition. The checked-in [approved asset catalog](scripts/handoff/approved.json) pins the original and approved release paths. New working editions belong in new folders. Later approvals need reviewed additions to the catalog and release checks. The exchange grows by whole, unique file contents. Do not treat a synced object store as your only backup.

## Set up either Windows computer

Use 64-bit Blender **5.3.1**. Python 3.11+ with its standard library is sufficient for preservation. The commands use Blender's bundled Python 3.13.13 because a Python launcher may exist without any registered interpreter. Set `BLENDER_PATH` to the full executable path for a nonstandard installation. Start PowerShell in the project root. For recovery without a project, start in any folder.

```powershell
$ErrorActionPreference = 'Stop'
$blender = if ($env:BLENDER_PATH) { $env:BLENDER_PATH } else {
    Join-Path $env:ProgramFiles 'Blender Foundation\Blender 5.3\blender.exe'
}
$python = Join-Path (Split-Path -Parent $blender) '5.3\python\bin\python.exe'
$vault = Join-Path $HOME 'WinterCafe-Preservation'
$work = Join-Path $HOME 'WinterCafe-Work'
$tool = Join-Path (Get-Location) 'scripts\preservation\preserve.py'
function Invoke-CafeCheck {
    param([string]$Program, [Parameter(ValueFromRemainingArguments=$true)][string[]]$Arguments)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Check failed with exit code $LASTEXITCODE" }
}
Invoke-CafeCheck $blender '--version'
Invoke-CafeCheck $python '--version'
```

Use Git for Windows for `inventory` and `create`. Check `manifest.json` under `environment` for the workstation versions. Blender and the included source files suffice to open and check the artwork offline. For the separate browser application the recorded environment used Node 26.15.1 and npm 11.21.3. In a **new** worktree with network access, `npm.cmd ci` installs the locked dependencies. Install the Playwright Chromium build separately with `npx.cmd playwright install chromium` if running browser tests. No browser installation is required for the recovery drill.

## Close a milestone on the active computer

1. Save and close the working copy. Keep Blender, export jobs and other writers idle. Confirm source control status, including untracked sources. Commit and push only reviewed source changes through your usual Git workflow when ready. An uncommitted package preserves working bytes but cannot restore staging, branches, reflogs or history.
2. Compare with the previous package before switching computers. Preserve any new or changed artwork even if Git ignores it. Check `inventory` for skipped files, reviewed source credits and the required inputs. The inventory JSON below is optional and uses a unique filename.
3. Create the version locally in a directory outside the checkout and OneDrive. Allow space for both the complete package and an extracted copy, about 3 GB combined at this milestone, plus working space.

```powershell
git status --short --branch
$inventory = Join-Path $env:TEMP ("cafe-" + [guid]::NewGuid().ToString('N') + ".json")
Invoke-CafeCheck $python '-B' $tool 'inventory' '--out' $inventory
Invoke-CafeCheck $python '-B' $tool 'create' '--milestone' '2B.3C.1' '--out' $vault
```

The output names a new `WinterCafe-2B.3C.1-<UTC>-<Git prefix>-<unique suffix>` directory. Save its name, Git revision, `assets.zip` SHA-256 and `preserve.py` SHA-256 in a separate trusted record. Check the new package and test a restore before treating the milestone as protected. A failed run may leave an incomplete new folder. Ignore versions without a successful verification and a completion receipt. Rerun under a fresh version.

The package has five files. Keep them together.

| File | Purpose |
| --- | --- |
| `assets.zip` | Working tree under `project/`, including hidden paths and both original handoffs. Includes the exact UTF-8 manifest at ZIP root. |
| `manifest.json` | Paths, bytes, SHA-256, Git state, provenance, versions, scene signatures, history gaps, inventory and storage totals. |
| `SHA256SUMS.txt` | SHA-256 of the other four files. Written after verifying the archive and rechecking the source. |
| `preserve.py` | Offline verification, comparison and restore tool. Matches the project copy in the archive. |
| `ASSET_MANAGEMENT.md` | This guide. |

`create` writes a full ZIP64-capable snapshot without recompressing already compressed archives and images. It validates the known 3B inputs, archived masters, runtime export and release evidence. It rejects drift at pinned release paths. For a later artistic revision keep the approved files, add new work under a new path, update the source and license records and extend `scripts/preservation/inventory.py` and the Blender check for the new baseline. `--milestone` changes only the package label. Verification of 3B does not certify new scenes.

## Verify a received package

Use the version **agreed on both machines**. Do not guess from modification times. Enter the folder name and independently retained ZIP digest when prompted. On a trusted checkout use the project tool. Without a checkout, authenticate the supplied bootstrap script with the independently recorded script digest before running it. The SHA-256 receipt in a folder can detect accidental damage but an attacker could replace the entire folder.

```powershell
$version = Read-Host 'Exact package folder name'
$pkg = Join-Path $vault $version
$pin = Read-Host 'Independent SHA-256 of assets.zip'
if ($pin -notmatch '^[a-fA-F0-9]{64}$') { throw 'Invalid ZIP digest' }
if (-not (Test-Path -LiteralPath $tool -PathType Leaf)) {
    $tool = Join-Path $pkg 'preserve.py'
    $toolPin = Read-Host 'Independent SHA-256 of preserve.py'
    if ((Get-FileHash -LiteralPath $tool -Algorithm SHA256).Hash -ne $toolPin) { throw 'Untrusted tool' }
}
Invoke-CafeCheck $python '-B' $tool 'verify' $pkg '--sha256' $pin
$manifest = Get-Content -Raw -Encoding UTF8 -LiteralPath (Join-Path $pkg 'manifest.json') | ConvertFrom-Json
$manifest.git
$manifest.environment
$manifest.files | Where-Object { $_.knownCopiesBeforePackage -eq 1 } | Select-Object git,bytes,path
```

`verify` checks all four external hashes, member names, counts, lengths, embedded manifest equality and every decompressed file digest. Use only packages from a trusted source. The ZIP is unencrypted. Store privately. Do not publish the asset collection.

## Transfer a complete milestone for recovery

1. On the outgoing machine run the milestone steps, verify and perform the isolated check below. Record the selected version and hashes. Do not start editing on the other machine yet.
2. Keep the independent checkout outside OneDrive. Use a separate backup path at `$env:OneDrive\WinterCafe-Assets\Milestones\<version>`. Check `Get-ChildItem Env:OneDrive*` and `Test-Path -LiteralPath $env:OneDrive` on each computer, and confirm the intended account. Keep both the Git directory and live Blender work outside this exchange. Use the automated backup command above or follow the manual steps here.
3. **When ready to sync**, use File Explorer to **copy** the entire completed version folder there exactly once. Do not merge versions. The included source-assets tree, ignored recovery maps, scripts and approvals travel as a unit. Do not synchronize a second live copy of loose maps over a worktree. Wait for transfer completion and check for sync errors. On the receiving computer select **Always keep on this device** for that version, then wait for local availability as described in [Microsoft’s Files On-Demand guide](https://support.microsoft.com/en-us/onedrive/save-disk-space-with-onedrive-files-on-demand-for-windows).
4. Copy the complete version folder to a new path under `$vault` on the recipient. Verify locally using the independent hash. If the destination exists, verify it and keep conflicts separate. An offline external drive can carry the same five files. A OneDrive folder or a green status icon alone does not prove backup integrity.
5. Check any existing work before restoring. Use the project tool for `--extras`. An ordinary Git checkout may report missing ignored assets and newline differences. Be especially careful with the two camera JSON files whose exact bytes are pinned. Inspect differences and back up each divergent worktree separately before manual reconciliation.

```powershell
$existing = (Get-Location).Path
& $python -B $tool missing $pkg --root $existing
& $python -B $tool compare $pkg --root $existing --extras
```

`missing` checks expected paths only. `compare` also checks sizes and SHA-256. `--extras` includes new in-scope paths, including ignored scenes. Differences return a nonzero exit status. The standalone bootstrap supports `missing` and `compare` with explicit `--root` and without `--extras`. Neither mode copies files. Use a new restore directory for each incoming version.

## Isolated drill or recovery after losing a computer

On a fresh machine install the same Blender version, recover the five files from independent storage, run setup and verify above, then restore locally. A Git server, Node, network connection, Blender add-ons and old absolute texture paths are unnecessary for this standalone drill. Use `$env:TEMP` in place of `$work` for a disposable test. Do not use a temp folder for ongoing work.

```powershell
$dest = Join-Path $work ($version + '-' + [guid]::NewGuid().ToString('N').Substring(0,8))
Invoke-CafeCheck $python '-B' $tool 'restore' $pkg '--to' $dest '--sha256' $pin
$restoredTool = Join-Path $dest 'scripts\preservation\preserve.py'
Invoke-CafeCheck $python '-B' $restoredTool 'compare' $pkg '--root' $dest '--extras'
Invoke-CafeCheck $python '-B' (Join-Path $dest 'blender\phase2b3b\transfer.py') 'check'
$sceneCheck = Join-Path $dest 'scripts\preservation\check_blender.py'
$result = Join-Path (Split-Path -Parent $dest) ((Split-Path -Leaf $dest) + '-scene.json')
Invoke-CafeCheck $blender '-b' '-t' '4' '--factory-startup' '--disable-autoexec' '--python-exit-code' '1' '-P' $sceneCheck '--' '--result' $result
Invoke-CafeCheck $python '-B' $restoredTool 'compare' $pkg '--root' $dest '--extras'
```

`restore` requires a nonexistent destination and uses exclusive file creation. It refuses unsafe Windows paths, case collisions and unexpected ZIP members. If interrupted, keep the partial directory separate and use another new destination. The scene check captures the original verifier's result in memory, writes only a new external JSON and never saves either scene. It compares all saved verification fields, A–F camera exports, protected geometry, authored topology and placements, lighting, packed image data, linked libraries, glTF sidecars and the runtime GLB.

Open `blender\authored\phase2b3c\Winter-Cafe-2B3C.blend` under a verified 3C restore and save a new named edition. The standalone restore contains the actual working files but no `.git`. Preserve the standalone copy if the remote is unavailable.

### Resume Git development

For a normal Git-enabled workspace, obtain a separate trusted checkout at `$manifest.git.revision`. If needed use `git clone --no-checkout <your-remote> <new-local-clone>` and `git -C <new-local-clone> switch --detach <revision>` on that new clone only. Use a second unused destination. The optional local clone mode copies Git history from the supplied local repository, populates only the new index at that revision and writes the snapshot bytes directly, including uncommitted changes.

```powershell
$repo = Read-Host 'Path to trusted local Git checkout at the recorded revision'
$dev = Join-Path $work ($version + '-dev')
Invoke-CafeCheck $python '-B' $tool 'restore' $pkg '--to' $dev '--sha256' $pin '--git-from' $repo
Invoke-CafeCheck $python '-B' (Join-Path $dev 'scripts\preservation\preserve.py') 'compare' $pkg '--root' $dev '--extras'
git -C $dev status --short --branch
git -C $dev remote -v
```

The new clone initially points at the local repository. Review the remote, branch and working changes before normal development. If the source was detached, create a new branch in the new workspace before committing. Never run a forced checkout or clean on the recovered work. Rerun the Blender check on this computer and confirm the digest before leaving the outgoing computer behind. If Git history was lost everywhere, the ZIP cannot recover it.

## Scope and limits

- The working tree inventory covers reviewed project directories, root project documents and configuration, Blender source formats, `.blend1` backups, reference captures, audit PDFs, provenance, runtime assets, the two handoffs and selected ignored `.local` recovery, reference and provider data. `inventory.py` contains the selection policy. Review it when introducing a new file type, root or source library. Never place credentials among project files. Filename filtering cannot detect arbitrary secrets embedded in an asset.
- `knownCopiesBeforePackage` counts equal bytes in the selected tree and the handoff ZIPs. It does not count Git objects, packed subresources inside Blender scenes, caches or remote systems. Multiple paths on one drive are a single failure domain. Sizes are logical file lengths, so archives and copies count separately.
- The first package’s `history` array identified the then-missing original 2B.1 baseline and generated outputs, the two absent 2B.2 working scenes, loose bakes and recovered source paths. Those recovered during Stage 3 are now preserved separately. Compare with `artifacts/phase2b2/baseline-preservation.json` before calling them originals. The older unoptimized GLB and chat reference illustration are unavailable locally. The optimized GLB contains derivative textures. The 3B build uses the recovered lineage recorded in `artifacts/phase2b3b/asset-manifest.v1.json`.
- Exclusions include Git internals, user settings, secrets, dependency and driver caches, logs, build and test outputs, scratch extracts and temporary review proofs. `artifacts/preservation/` holds post-package reports and is excluded to prevent recursive snapshots. Retain the version receipt separately. No credentials, Git LFS changes, installs or transfers are required by these tools.
- The included generated surface plates and PDFs avoid optional regeneration dependencies. The desktop used NumPy 2.3.4, Pillow 13.0.0, ReportLab 5.2.0 and pypdfium2 5.16.1 for auxiliary production tasks. Fonts, application installers, drivers and those packages are outside the backup. Rebuilds, image pixels and render times can vary across systems. See `blender/phase2b3b/README.md` for independent rebuild steps in a separate copy.
- Test a restore after each completed milestone and periodically from independent storage. Before retiring any copy, verify the replacement on another device and keep an earlier known-good version. For regression tests run `& $python -B scripts/preservation/test_preservation.py -v` in the project.
