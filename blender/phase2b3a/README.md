# L’hiver | Phase 2B.3A | Winter evening

[Entrance](../../artifacts/phase2b3a/cycles-A-1920x1080.png) · [Hearth](../../artifacts/phase2b3a/cycles-D-1440x900.png) · [Original entrance](../../artifacts/phase2b2/cycles-A-1440x900.png) · [Audit](../../Winter-Cafe-Technical-Audit-Phase-2B.3A.pdf)

## Working files

Open [Winter-Cafe-2B3A.blend](../authored/phase2b3a/Winter-Cafe-2B3A.blend) with Blender 5.3.1. Camera A is active at 1920 × 1080. Select Camera_D and set 1440 × 900 for the hearth. Keep vertical sensor fit. The scene is packed. Save artistic edits under a separate filename before scripted rebuilds.

The [recovery](../authored/phase2b3a/recovered-2B2.blend) is a reconstruction from repository revision 315dad7. Original ignored masters were absent. The 2B.2 reference images remain the comparison authority. The isolated re-export produced 10,216 meshes and 228,685 triangles, with different GLB bytes from the historical export. The recovered fireplace matches the recorded 413 meshes and 49,876 triangles. See [recovery evidence](../../artifacts/phase2b3a/recovery/). No Blender file in this directory replaces the archived 2B.2 source.

## Reproduction

Use PowerShell at the project root with the existing Node dependencies, Chromium and Blender 5.3.1. The delivered archive includes both packed Blender scenes, the new input maps and the reproduction scripts. With those inputs present, skip downloads and recovery. Only the final command rebuilds the PDF and needs ReportLab, Pillow and pypdfium2 in the selected Python environment.

```powershell
$blender='C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$python='C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe'
New-Item -ItemType Directory -Force .local | Out-Null
$env:OPTIX_CACHE_PATH=(Resolve-Path .local).Path

# For a fresh Git checkout without the archive only, run these three commands first.
# & $python blender/phase2b3a/sources.py
# & $python blender/phase2b3a/prints.py
# & .\blender\phase2b3a\recover.ps1

& $blender -b -t 8 --factory-startup --python-exit-code 1 -P blender/phase2b3a/studio.py -- final
& $blender -b --factory-startup --python-exit-code 1 -P blender/phase2b3a/verify.py
node.exe blender/phase2b3a/compare.mjs
$env:PYTHONPATH='.local/pdf3'
& $python blender/phase2b3a/audit.py
```

Select a stage number 1–6 instead of final for an intermediate study. Numbered stages use half resolution and 12 samples. The archived study 5 was rendered at full quality before the last refinements. Preserve existing studies before rerunning. The final stage rebuilds from the recovery, saves the packed working master, and renders both cameras at up to 256 samples. The script selects OptiX when available with a CPU fallback. The historic authoring recovery uses its stored CUDA profile. Times depend on the hardware and caches.

## Sources and handoff

- [CC0 maps](../../artifacts/phase2b3a/sources.json) come from [Poly Haven](https://polyhaven.com/license). Dark Wood is a visual approximation of walnut. Its creators are Dimitrios Savva, Rico Cilliers and Dario Barresi. Plastered Wall 02 is by Charlotte Baglioni. Bark Brown 01 and Rough Wood are by Rob Tuytel.
- [Prints](../../artifacts/phase2b3a/prints.json) use two Claude Monet reproductions from the [Art Institute of Chicago open access collection](https://www.artic.edu/open-access/open-access-images). Each API public-domain flag was checked. Source links and hashes are in the record.
- The supplied image informed the art direction. No reference imagery was composited into the scene. The new trim, lighting assemblies, flowers, snow field, boards and shaders are project work.
- The browser remains at winter-cafe/hearth-2b2-v1. Bake diffuse spill separately from specular reflections. Keep UV1 dedicated to lightmaps, UV0 for physically scaled surface detail. See audit page 8 for a transfer order and testing limits.
