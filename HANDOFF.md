# Winter Café handoff between Windows computers

Each computer has its own local Git clone, node_modules, Blender workspace and restore history. GitHub carries the code. OneDrive carries immutable asset snapshots under `WinterCafe-Assets\Exchange` and optional full recovery packages under `WinterCafe-Assets\Milestones`. Keep both computers' working trees, Git directories and live files outside every sync folder. Use one computer at a time for authoring.

**Start on the computer that has the complete artwork.** The first sender needs the approved originals and inputs. A fresh Git clone should receive the baseline. Save edits under new edition names. Close Blender and other asset writers before sending, receiving, backing up or rolling back.

## Phase 2B.3G.1 west counter

The primary started from accepted handoff `b5f766723c9ad7d403ab907da5d23904730484c9f3f4ddb66c069d02b6a3c758`. Check the current accepted history on both machines with `npm.cmd run handoff:status`. Use its normal incremental path. **Do not start another baseline for this edition.** The initial west study, corrected r2 and both selection records are four additional protected files. Use r2 for reproduction. Until a separately approved incremental send, the accepted parent lacks the new pins. Full status and verification against that parent will report the mismatch. See [local checks](PHASE2B3G1.md#verification-and-decision). The seven browser derivatives and their manifest travel with the matching source. Keep raw qualification evidence out of the exchange.

After a separately approved source and asset transfer, verify the received artwork with `npm.cmd run handoff:verify -- --deep` and the [west edition check](blender/phase2b3g1/README.md). Follow [second-computer qualification](PHASE2B3G1.md#qualify-a-second-computer) for the browser. An older receipt covers the earlier edition only. No new shared publication is part of this artistic review.

## Phase 2B.3F runtime check

The [progressive edition](PHASE2B3F.md) keeps the 3E r2 artwork and existing protected inventory. Use the Git versions of the compact browser textures and [edition hashes](public/assets/hearth/phase2b3f/v1/edition.json). Keep local benchmark runs outside the shared exchange. For independent qualification, use the [Windows procedure](blender/phase2b3f/README.md) on matching code and browser asset versions. Running the qualification does not initialize or publish a baseline.

## Current artistic edition

Phase 2B.3E pins the new [inset-lamp reference](blender/authored/phase2b3e/Winter-Cafe-2B3E-r2.blend) together with all the original inputs. Retrieve the exact file by hash. A Blender resave can change bytes even if transforms agree. Use the [catalog](scripts/handoff/approved.json), [release inventory](artifacts/phase2b3e/release.json) and [verification procedure](blender/phase2b3e/README.md). Browser files travel with the matching Git source. Run `npm.cmd run handoff:verify -- --deep` before switching. Use `npm.cmd run handoff:send -- --dry-run --milestone 2B.3E` for a nonpublishing review. Keep test output and any development encoder in local storage. There is no automatic handoff or shared baseline in this study.

### Earlier espresso master

[Phase 2B.3C.1](PHASE2B3C.md) adds a packed scene and ten required raster plates. The [readiness report](artifacts/phase2b3c/handoff-readiness.json) compares the protected paths with the earlier Git catalog. At review time this workstation had no accepted or visible shared baseline. Confirm the exchange on both computers before first publication. The local Git work must be reviewed and published separately before a reproducible send. A 3B checkout cannot validate the new pins.

### Local 2B.3D.1 resource test

The [release checksums](artifacts/phase2b3d1/release.json) cover Git-delivered derivatives. Both approved source editions, the two earlier packed studies and the 3A image `print0.jpg` remain in the existing protected inventory. Run `py -3 -B blender/phase2b3d1/inventory.py` after receiving protected inputs. Use the [second-machine test](blender/phase2b3d1/README.md) in a new local folder. The benchmark runs from Git assets alone. Keep raw development traces and test profiles out of OneDrive.

### Local 2B.3D study

The latest approved room is still 2B.3C.1. Both `Hearth-study-v1.blend` and `Hearth-study-v2.blend` under `blender/authored/phase2b3d/` are required working files under the existing inventory rules. Keep the source scripts, [v1](artifacts/phase2b3d/working-edition.json) and [v2](artifacts/phase2b3d/v2/working-edition.json) records and browser files under Git. Check the packed study with [working.py](blender/phase2b3d/README.md) on the receiving machine. Never point a live Blender workspace at the exchange. No shared baseline was established during the study.

## Activate each computer

Review and publish the handoff tooling through your normal Git workflow first. Both clones need the same reviewed commit on the same upstream branch. The utility never commits or pushes. Check any existing workspace for local work before updating. Use the following in PowerShell in the independent clone.

```powershell
Set-Location -LiteralPath 'C:\Development\ambienceGenerator'
git status --short --branch
git remote -v
git fetch origin
git log --oneline HEAD..origin/main
```

With a clean checkout and the incoming commits reviewed, run the following.

```powershell
git merge --ff-only --no-overwrite-ignore origin/main
npm.cmd ci
npm.cmd run handoff:doctor
Get-ChildItem Env:OneDrive*
```

For a computer without a clone, use a **new** destination. Leave the old synchronized copy alone.

```powershell
New-Item -ItemType Directory -Force -Path 'C:\Development' | Out-Null
git clone --branch main https://github.com/gkuo06/AmbienceGenerator.git 'C:\Development\ambienceGenerator'
Set-Location -LiteralPath 'C:\Development\ambienceGenerator'
npm.cmd ci
npm.cmd run handoff:doctor
```

Install Git for Windows and Node with npm. The handoff tools use Python 3.11+ and the standard library. The launcher tries Blender's bundled interpreter, the Windows launcher and Python on PATH. Use Blender 5.3.1 for the current approved deep check. For a nonstandard installation, set either or both variables before the npm commands.

```powershell
$env:BLENDER_PATH = Read-Host 'Full path to blender.exe'
$env:WINTERCAFE_PYTHON = Read-Host 'Full path to python.exe'
npm.cmd run handoff:doctor
```

Confirm the same OneDrive account on both machines. The default preference is OneDrive, then the personal and business environment variables, then detected Windows account roots. On each machine run the following once. Initialization writes **only local settings**. You can use a short distinct `--computer` name if your Windows computer names coincide.

```powershell
npm.cmd run handoff:init
npm.cmd run handoff:status
```

For a different account or storage volume, choose existing local parent directories and use absolute paths. This example uses the commercial account and separate local storage. Keep recovery copies separate from the exchange. Repeated init calls keep unspecified options. A profile with an accepted history cannot be redirected to a different exchange.

```powershell
$assets = Join-Path $env:OneDriveCommercial 'WinterCafe-Assets'
npm.cmd run handoff:init -- --exchange (Join-Path $assets 'Exchange') --milestones (Join-Path $assets 'Milestones') --stage (Join-Path $HOME 'WinterCafe-Restores') --vault (Join-Path $HOME 'WinterCafe-Preservation')
```

Run `handoff:doctor` to see the paths. The machine profile defaults to a checkout-specific directory under `%LOCALAPPDATA%\WinterCafe\handoff`. It holds settings.json, accepted.json, activity.jsonl, local receipts, status cache, check results and the restore journal. The default restore path is its restores subdirectory. The backup vault is `$HOME\WinterCafe-Preservation`. The optional `WINTERCAFE_HOME` environment variable selects a separate local profile. Keep the same profile for the life of the exchange. Avoid switching profiles when an installation is pending.

## Publish the first shared baseline

Only the computer with the verified artwork should perform these steps. Confirm the Exchange directory is new or empty on **both** computers and OneDrive has finished downloading earlier activity. A missing folder on a paused computer can look like an empty exchange. Keep an independent full backup.

```powershell
npm.cmd run handoff:verify -- --deep
npm.cmd run handoff:backup -- --milestone 2B.3C.1
npm.cmd run handoff:send -- --baseline --dry-run
npm.cmd run handoff:send -- --baseline --milestone 2B.3C.1
npm.cmd run handoff:status
```

Stop on any nonzero exit. Record the displayed handoff ID. OneDrive sync is still unconfirmed after a local send. Check the tray app for transfer progress, quota and errors. Wait for its up-to-date indication on the sender and then the receiver. Match the handoff ID on the other computer. The receiver can use **Always keep on this device** on Exchange. Run the following on that computer.

```powershell
npm.cmd run handoff:status
npm.cmd run handoff:receive -- --dry-run
npm.cmd run handoff:receive
npm.cmd run handoff:verify -- --deep
npm.cmd run handoff:status
```

After receipts sync, the sender's status lists the other computer in `verifiedReceivingComputers` for an exact match. A local copy, tray icon or successful Git operation alone cannot prove delivery. The receipt is a report from the receiving tool within your trusted account. It is not digitally signed.

## Daily switch in either direction

| Direction | Before leaving | On arrival |
| --- | --- | --- |
| Desktop to laptop | Save and close on desktop. Review Git, preview and send. | Wait for sync on laptop. Check ID, preview, receive and verify. |
| Laptop to desktop | Save and close on laptop. Review Git, preview and send. | Wait for sync on desktop. Check ID, preview, receive and verify. |

On the departing computer, commit and push any reviewed source work yourself before sending. Source-only changes still need a handoff to associate the new commit with the same objects. Blender-only changes need no Git commit when the assets are already ignored. No changes reuse the verified previous handoff. Use `--milestone Study02` for a new artistic milestone label.

```powershell
git status --short --branch
npm.cmd run handoff:status
npm.cmd run handoff:send -- --dry-run
npm.cmd run handoff:send
```

On the arriving computer, review the reported branch, commit, pending paths and local edits. A fast-forward is opt-in. It requires the actual upstream tip to match the handoff and Git to prove ancestry. If code did not change, omit `--ff-only`. Use `handoff:init -- --fast-forward` to opt in persistently, or `--no-fast-forward` to disable it. No automatic merge commit, reset, stash or branch switch occurs.

```powershell
npm.cmd run handoff:status
npm.cmd run handoff:receive -- --dry-run --ff-only
npm.cmd run handoff:receive -- --ff-only
npm.cmd run handoff:verify
```

Use `npm.cmd ci` again when the lockfile changes. The tool checks Git status and remote tracking. A dirty tree, unpushed work or incompatible branch blocks publication or installation. Inspect `git status --short --branch`, `git log --oneline '@{upstream}..HEAD'` and `git log --oneline 'HEAD..@{upstream}'` before reconciling through normal Git tools. No source code is extracted from the exchange. If upstream advanced beyond the snapshot, ask the current author to send the corresponding new snapshot after reviewing the source. Never force a checkout.

## Asset policy and storage

The inventory starts from files Git actually ignores. Default roots include Blender authored editions, baselines, generated geometry and cameras, source-assets, selected reconstruction assets under .local/recover/blender, and the project’s `artistic-assets/` directory for future audio, cinematic footage, textures and models. Keep only project artwork and safe metadata there. Use `git check-ignore -v -- <path>` before authoring in a new location. A tracked source file stays in Git. The camera exports in Git have fixed line endings for Blender.

The approved catalog pins the protected paths and their SHA-256. Keep original scenes, reconstructed scenes and new named editions distinct. A changed approved file stops a handoff. Preserve the changed edition separately before restoring the approved bytes. Review catalog additions and provenance when approving a future release. An ordinary study in a new folder needs no catalog change. Required is the default. Blender rollback copies are optional. Every referenced object, including an optional one, must verify before installation. Optional status permits local absence of an unchanged optional file and identifies its role.

Use the same inventory rules on both computers. Patterns are case-insensitive shell wildcards against forward-slash relative paths. Repeat a flag for multiple patterns. Specifying a list replaces that list. The command below illustrates a custom already-ignored art directory. Do not exclude any approved input. Machine-specific settings stay in the local profile.

```powershell
npm.cmd run handoff:init -- --include 'library-assets/*' --exclude 'artistic-assets/proofs/*' --optional 'artistic-assets/review/*' --conflict-computer 'PreviousPC'
npm.cmd run handoff:status
```

Unknown ignored artistic files trigger review. Hard exclusions cover repository internals, dependencies, test and build outputs, cache and preview folders, sensitive filenames, known conflict suffixes, temporary files and machine settings. Explicit inclusion cannot authorize tracked files, credentials or arbitrary code. Review similarly named editions before allowing a suspected duplicate. No filename filter can identify every personal file, secret embedded in an asset or unknown conflict suffix. Keep private material outside the asset roots.

The exchange contains `Objects/<first two hash characters>/<SHA-256>`, immutable `Manifests/<ID>.json`, completion records under `Handoffs` and receiving records under `Receipts`. Snapshots identify their parent, computer, UTC creation time, Git project, branch and commit, Blender version, milestone, path, role, size, digest and provenance. A new edition with identical bytes adds a path without duplicating its object. An edited .blend needs a new complete object. Objects, manifests, local restore records and backups have no automatic garbage collection.

Status uses file metadata to reuse cached hashes and the local tracking reference. Send, receive and verify perform full content checks. Dry runs record local diagnostics but leave the exchange, working files, Git refs and accepted handoff unchanged. Large transfers need room for staging, pre-change copies and the installed assets. Check local free space and cloud quota independently. OneDrive can be paused or offline without the application knowing.

## Conflicts and interrupted transfers

Compare the last accepted snapshot, current local hashes and the incoming snapshot. Unchanged files stay in place. Remote-only edits install after all objects verify. Local-only edits survive. Matching independent edits need no extra copy. A rename is inferred from equal bytes across an addition and removal. A rename with edits appears as an addition and removal.

- When both versions differ, the first real receive saves both available versions in a unique local restore directory under `original` and `incoming` and stops before installing anything. Review the named files. For Blender work, save the independent edit under a fresh edition name first. Use the actual 64-character handoff ID printed by the tool. The explicit choice applies to **all current conflicts**. For different choices per path, first reconcile individual paths manually after saving independent versions. Run only one of these alternatives.

```powershell
$id = Read-Host 'Exact incoming handoff ID'
npm.cmd run handoff:receive -- --resolve local --handoff $id
```

```powershell
$id = Read-Host 'Exact incoming handoff ID'
npm.cmd run handoff:receive -- --resolve incoming --handoff $id
```

A local choice leaves differences to publish in a later send. No exact-match receipt is claimed until the asset sets match. If a protected file differs, preserve your copy outside the protected path and restore the approved version. Explicit resolution cannot overwrite an approved master. A remote deletion leaves the former bytes on disk. The local retained list suppresses their reintroduction while unchanged. An edited retained file becomes local work again. A local removal is treated as intentional unless you request restoration.

```powershell
npm.cmd run handoff:receive -- --restore-missing
```

- A handoff record can arrive before its manifest, parents or objects. Wait for both computers to finish syncing. In Explorer, right-click the Exchange folder and choose **Always keep on this device**. Check free space, account, paused sync and error icons. With OneDrive online, a read can request hydration. Retry with the following commands.

```powershell
npm.cmd run handoff:receive -- --hydrate
npm.cmd run handoff:verify
```

- A corrupt digest stops the operation. Recover from a separately verified copy. Never hand-edit an object or receipt. A stopped send can leave unreferenced objects or a manifest without a completion record. They cannot authorize an installation. An orphan manifest blocks the receiver even when an older version is complete. Retry send on the originating machine using the same options and unchanged inputs. A matching local draft can publish the missing completion record. If only the local acceptance step failed after the record was written, run receive to adopt the verified handoff. The client never prunes history.
- An interruption before installation leaves disposable staging materials. A failure during installation keeps a durable journal. Stop writers and use the command below. Rollback checks destination hashes before restoring originals and removes only newly installed transaction files whose bytes still match staging. If a newer local edit is found, save it separately and reconcile with the preserved versions first. An already committed installation remains accepted. Retry receive to issue a missing receipt. Git fast-forwards are independent and never reset by asset rollback.

```powershell
npm.cmd run handoff:status
npm.cmd run handoff:rollback
npm.cmd run handoff:receive -- --dry-run
npm.cmd run handoff:receive
```

- Multiple history tips indicate independent publishers. Stop both. Create separate local full backups on both computers. Wait for sync to settle, compare the named manifests and preserve both sets of editions. Manually consolidate under new filenames in an independent working copy and verify it. Agree on one source commit and one sender. Use a fresh machine profile and a new empty Exchange directory on each computer for the reconciled baseline. Keep the old exchange and both backups intact. Do not choose a winner by timestamp.
- If a partial publication or damaged history cannot be recovered from a verified copy, use the same separate-exchange procedure. Example for a new agreed exchange named Exchange-Reconciled, after all original installation journals are closed and both versions are secured.

```powershell
$env:WINTERCAFE_HOME = Join-Path $env:LOCALAPPDATA 'WinterCafe\Reconciled'
npm.cmd run handoff:init -- --exchange (Join-Path $env:OneDrive 'WinterCafe-Assets\Exchange-Reconciled')
```

Keep that profile selected in later sessions. Only the agreed sender runs the baseline procedure.

## Independent milestone backup and disaster recovery

The existing preservation tool makes a five-file full snapshot including source, ignored assets, source credits and the offline verifier. A backup does not store Git internals. Keep Git history separately. Use one of the following commands. Each invocation creates a new version. Never use the incremental exchange as your only backup.

```powershell
npm.cmd run handoff:backup -- --milestone 2B.3C.1
npm.cmd run handoff:backup -- --milestone 2B.3C.1 --to-milestones
```

The second command copies a verified full package to a new Milestones subdirectory, with the receipt last. Keep the printed ZIP digest and the preserve.py digest independently. Confirm OneDrive delivery on the other computer and keep a disconnected copy. Test the restore before retiring any machine.

If GitHub is available, start a new clone as above and use **receive** for daily setup. For disaster recovery, hydrate and copy the selected five-file milestone from independent storage to a new local vault folder first. From a trusted checkout, use the installed Python reported by `handoff:doctor`. Verify the independently retained ZIP digest. Extract into a new isolated directory. Never unpack over an active checkout.

```powershell
$python = Read-Host 'Absolute path to Python 3.11 or newer'
$pkg = Read-Host 'Full local path to the completed version folder'
$sha = Read-Host 'Independently retained SHA-256 of assets.zip'
$dest = Join-Path $HOME ('WinterCafe-Restores\' + [guid]::NewGuid().ToString('N'))
$tool = Join-Path (Get-Location) 'scripts\preservation\preserve.py'
& $python -B $tool verify $pkg --sha256 $sha
if ($LASTEXITCODE -ne 0) { throw 'Verification failed' }
& $python -B $tool restore $pkg --sha256 $sha --to $dest
if ($LASTEXITCODE -ne 0) { throw 'Restore failed' }
& $python -B $tool compare $pkg --root $dest
```

For recovery without Git or a checkout, see [the offline bootstrap and isolated Blender drill](ASSET_MANAGEMENT.md). Reconcile the separate restored tree against the matching Git revision. Freshly checked-out text can differ in line endings. The two pinned camera exports have path-specific Git attributes. Use a matching package and verify the bytes before starting Blender work. Keep approved originals separate from reconstruction folders and named editions.

## Maintenance and testing

```powershell
npm.cmd run handoff:test
npm.cmd run handoff:verify -- --deep
```

The handoff tests create temporary local clones and a simulated exchange, independent of configured OneDrive accounts. Deep verification uses the existing release-specific Blender scripts with automatic script execution disabled. It checks the 3A, 3B and 3C masters, source manifests, camera transforms, scene geometry, textures, runtime GLB and glTF sidecars. It opens the scenes read-only. Add separate verification records when approving new artistic milestones.
