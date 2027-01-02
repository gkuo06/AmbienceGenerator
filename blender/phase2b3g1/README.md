# West counter · G.1 workshop

Use the independent checkout. The browser only needs the tracked code and `public/assets/west/v1/`. Both G.1 study files and both adjacent selection records travel with the protected artwork. Use the [r2 working copy](../authored/phase2b3g1/r2/West-Counter-G1-r2.blend). The first study retained 55 images when Blender dropped an unused packed image. R2 retains all 56, including Image_16, with explicit fake users. Both scans are byte-identical. See [provenance](provenance.json), [the study](../../PHASE2B3G1.md), [the protected catalog](../../scripts/handoff/approved.json) and [runtime hashes](../../public/assets/west/v1/edition.json).

## Rebuild a study

These commands use a fresh folder for every attempt. Use the existing Blender 5.3 installation or set `BLENDER_PATH` to the executable. Set `BASISU` to the local Basis Universal 1.16.3 executable. For the plate script use Python with NumPy and Pillow. The recorded run used Blender 5.3.1, NumPy 2.3.4 and Pillow 13.0.0. No downloaded model, font or encoder is required in the browser.

```powershell
Set-Location C:\Development\ambienceGenerator
$env:PYTHONDONTWRITEBYTECODE = "1"
$study = Join-Path $HOME ("WinterCafe-Work\West-study-" + (Get-Date -Format yyyyMMdd-HHmmss))
$blender = $env:BLENDER_PATH
if (!$blender) { $blender = (Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender *\blender.exe" | Sort-Object FullName -Descending | Select-Object -First 1).FullName }
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blender/phase2b3g1/verify_edition.py
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blender/phase2b3g1/edition.py -- build "$study\runtime" "$study\edition\West-Counter.blend"
python -B blender/phase2b3g1/plates.py "$study\work" "$study\runtime" --blocks
```

The 3C hash is checked on entry and exit. The working file keeps the original arrangement, replaces only the material on 18 guest doors and returns, and links seven instances to the reduced scan. The independent mesh template is hidden. The display arrangement, woodwork profiles, glazing and illumination for interactive use live in the three `src/world/west*.ts` modules. The master remains a comparison asset. Repeated Blender saves can differ at the byte level. Preserve the original pinned copies.

The selected 3C counts include the guest face, short returns, counter assembly, complete case and pastry collections. Exclude the back service doors, shelves, machine, local fixtures and grinders. The new scene and its JSON record belong in a fresh directory under `blender/authored/` when a new edition is accepted. New edits always get a new version. For uploads, follow [HANDOFF.md](../../HANDOFF.md).

## Capture and replay

Run `npm.cmd run west:qualify -- $run --suite primary` using the [hardware procedure](../../PHASE2B3G1.md) first. A trial folder contains a production tree and a release directory with camera matrices and the compressed triangle replay. Use Python 3.11+ with NumPy. The primary proof in this phase uses the actual pre-edit Progressive record as the second argument. The command below uses the same build with the experimental switch off on a fresh machine.

```powershell
python -B blender/phase2b3g1/validate.py "$run\release" "$run\release\B-capture.json"
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P blender/phase2b3g1/edition.py -- reference "$run\release\B-capture.json" "$run\cycles"
```

The reference command reopens **unchanged 3C**. It rotates the Three world once into Blender, transposes column-major storage, takes the vertical projection scale from the actual matrix and uses a 24 mm vertical sensor. No stored camera is edited. The production captures use a private Windows desktop. The full campaign on the primary also includes the historical pre-edit capture, three working iterations and the optional HD series. Copy `compare.html` to the root of that evidence folder. The viewer reads adjacent PNGs without a network connection. The complete evidence is intentionally absent from a fresh Git checkout.

`results.py` reads the 3F timer records. `benchmark.py` builds into a separate local folder and checks all public inputs against the edition manifest. `audit.py` uses ReportLab, Pillow and pypdfium2 to render and proof the audit from the archived campaign and reviewed JSON. Pass the evidence directory and a new local output folder. Keep private logs, qualification results, traces and draft PDFs outside source control.
