# From Blender to the browser · Hearth study v2

This recipe builds the right-hand armchair and the first bookcase east of the fireplace. The full 3C scene stays in the independent checkout. Only three files go over the wire in the most detailed mode. [Review the results](../../PHASE2B3D.md) or [compare the frames](../../artifacts/phase2b3d/compare.html).

`derive.py`, `verify.py` and `working.py` default to v2. Add `--edition v1` to the script arguments to inspect or reproduce the earlier ledge version. Keep the two releases separate.

## Start from verified inputs

Use Windows PowerShell from the independent checkout. These examples use Blender 5.3.1, Python 3.13 and the installed Node dependencies. The paths below discover the local Blender installation. Use the existing 5.3 build for a byte comparison. The benchmark launches real, windowed Chromium on a separate invisible Windows desktop. It never switches the user's desktop. The functional Playwright suite is headless.

```powershell
Set-Location C:\Development\ambienceGenerator
$blender = (Get-ChildItem "$env:ProgramFiles\Blender Foundation\Blender 5.3*\blender.exe" | Select-Object -First 1).FullName
$python = Join-Path (Split-Path $blender) '5.3\python\bin\python.exe'
$lab = Join-Path $env:USERPROFILE ("WinterCafe-Work\Hearth-" + (Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory -Path $lab
$tools = Join-Path $lab tools
npm.cmd run handoff:status
npm.cmd run handoff:verify -- --deep
& $python -B blender/phase2b3d/verify.py --full
& $blender -b -t 8 --factory-startup --disable-autoexec --python-exit-code 1 -P blender/phase2b3d/working.py -- check
```

The runtime-only gate `verify.py` works without protected inputs. With `--full` it also hashes the seven images and 3C master against the handoff catalog. The separate working edition contains two editable meshes, their material, both UV sets and the packed bake outputs. Its disconnected lighting images are data for the browser shader. It is useful for inspecting the reduced meshes. Use the approved 3C master for the full Cycles comparison.

## Build a new candidate

Pillow is the only additional Python package for the reduction and bake. Blender supplies NumPy. Use a directory with the matching Python ABI outside the repository. An existing directory with the package works offline. On a fresh workstation with pip available, install it into the isolated tools directory.

```powershell
& $python -m pip install --target $tools Pillow==13.0.0
$flags = @('-b','-t','8','--factory-startup','--disable-autoexec','--python-exit-code','1','-P')
& $blender @flags blender/phase2b3d/derive.py -- --out "$lab\candidate" --pillow $tools --rays 64
& $python -B blender/phase2b3d/verify.py --full --compare "$lab\candidate"
```

The generator refuses a pre-existing destination. A 12-ray preview is useful for checking placement and winding. Only the 64-ray edition is expected to match this release. Check the inventory for different Blender, Pillow or WebP versions if hashes change. Do not update a hash just to pass a check.

1. `references.py` validates the 3C SHA-256 before opening it. Selection uses the named oat chair, salon bay 03, its ten structural pieces and bounded joinery and lamp groups. No collision mesh or surrounding room is exported.
2. `derive.py` reads positions from the approved world-space meshes. Replaying the original chair generator supplies grid addresses only. Preserve the separate seat, plinth, bent shell, piping, tapered feet and ferrules. Reduce the parametric grids at their seams. The shell needs outward-facing triangles in a one-sided WebGL material. Rebuild the binding profile at each original pose, including lean and horizontal stacks. Transfer the atlas coastlines and book tooling procedurally. Keep the stepped bookend, rails, brass inlay and cornice. For v2, `inset_lamp` moves five volumes, scales the lamp to 59% and seats it on the measured middle board. Remove the old ledge and edge from both export and shadow geometry. Check the shelf contact and book clearances before baking from the new shade position.
3. `surfaces.py` transfers the high-resolution chair normals into the reduced tangent frames by common surface parameters. This avoids casting across the cushion gap. It filters the approved woven textile, uses photographed walnut and preserves the 3B spine masks. Raised bands, hinge recesses, metal foil and shade seams become surface detail. Narrow edges and hardware share swatches. Shared book designs occupy the same surface tiles.
4. `irradiance.py` packs a separate texel-centred UV1 layout for each placement. It traces cosine-weighted samples against the evaluated high-detail local meshes and simple floor, chimney and rear wall proxies. Hit albedo colors a single approximate bounce from a fixed warm room field. Local shelf strips and lamp contributions use visibility tests. Alpha holds short-range visibility for diffuse image-based light. RGB stores half the linear irradiance. The 192² contact mask traces the rug under the chair, fading at the existing receiver edges. No fire is baked.
5. `gltf.py` consolidates the selected meshes into two independently culled draws. It maps Blender (x, y, z) to glTF (x, z, −y) once. Positions and normals use float32. Indices and normalized UV pairs use 16 bits. Four embedded WebP maps share one material. Geometry and surface detail ship together. The two lighting PNGs are requested only in C.
6. Review the GLB and the matched views before copying a candidate into a **new** version under `public/assets/hearth/phase2b3d/`. Update the selector, bounding envelope, inventory and regression fixtures together. `working.py -- create` imports the selected release, packs the maps and reopens it. It refuses to replace an existing edition or its opening record. Never save over a protected input.

## Measure and reproduce the comparisons

Supply a separate production build of the original browser, or use the new build’s unmodified default for an A repeat. The recorded A timings used the original production build before any visual edits. Use an idle workstation, one browser at a time. Do not run Cycles, another benchmark or the browser suite concurrently.

```powershell
npm.cmd run build
& $python -B blender/phase2b3d/background.py dist "$lab\original" A 3 60000
& $python -B blender/phase2b3d/background.py dist "$lab\study" BC 3 60000
& $python -B blender/phase2b3d/background.py dist "$lab\materials" GB 3 15000
& $python -B blender/phase2b3d/background.py dist "$lab\shelf" BC 0 60000 --shelf
& $blender @flags blender/phase2b3d/references.py -- "$lab\reference" "$lab\original\A-capture.json"
```

Each timed run uses a fresh browser context. `measure.mjs` starts and stops an isolated Vite preview on port 4391. Use zero rounds for quick captures. The script requires a visible document inside the private desktop and rejects software adapters, an unexpected variant, missing fireplace, wrong frame dimensions, incomplete route or browser error. The wall-clock figures describe that background desktop. A visible foreground tab on a different display may behave differently.

The optional GB probe disables the four atlas reads on the loaded B material for G, with a neutral constant finish. It uses the same loaded geometry, drawing distance and lights. Treat the difference as a whole-frame shading estimate, including shader changes. G is available only inside the measurement harness.

`summarize.py study` checks the evidence under `artifacts/phase2b3d/`, verifies identical cameras, collider lists and hashes, and creates `runs.csv` and `comparison.json`. `review.py` measures corresponding crops. Both refuse to overwrite evidence. For a fresh package, point their evidence root at a new directory populated with the same folder names or run them in a disposable copy. Use `audit.py <fresh-directory>` with Pillow, ReportLab and pypdfium2 to typeset and raster-check the review.

## Runtime contract

The selector only runs on loopback. A is the default, including invalid options and the legacy Blender export. B and C use the same GLB. The builder executes the original generation sequence, preserving seeded furnishings, shared batches and all colliders. The study waits for the fireplace to finish compacting shared batches before removing its own labelled instances. Failure leaves both original pieces visible. Teardown restores them in reverse order and releases the model, the C material clone and receiver material. The library owns shared geometry, image bitmaps and textures until world disposal.

C uses the standard Three material with a local lighting hook. It replaces hemisphere diffuse, attenuates diffuse environment fill with visibility and retains direct lights, live fireplace shadows and reflections. The chair mask replaces one existing radial contact material. Inspect the lighting chunk and compare B against C after changing Three.js. A failed GLB, incompatible atlas or missing bake must restore the two original pieces. Keep all URLs local and run the browser regressions before offering a new candidate.
