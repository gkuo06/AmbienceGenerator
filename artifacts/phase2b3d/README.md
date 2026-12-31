# Reading the browser integration evidence

[Open the comparison viewer](compare.html) locally or use the [results and decision](../../PHASE2B3D.md). Each image is a real render. Only the folder named `reference` uses Blender Cycles. The other frames are browser canvas captures. A filename such as `C-A.png` means lighting configuration C viewed through entrance camera A.

| Location | Purpose |
|---|---|
| [shelf-before](shelf-before/) and [v2](v2/) | [Compare the shelf lamp](compare.html#lamp) at walking height and up close. These captures use the same poses before and after. See the [v2 working edition receipt](v2/working-edition.json). |
| [original](original/) | Accepted A baseline on the unchanged production build. Three 60-second runs at D and three walking. |
| [study](study/) | Accepted B and C trials. [Summary](study/comparison.json) and [individual trials](study/runs.csv). |
| [reference](reference/) | Three 16-bit Cycles references and transform checks against the accepted A capture. |
| [materials](materials/) | Six supplemental 15-second D probes. G uses the B mesh with constant finishes. It cannot be selected from the app. See [timing notes](material-probe.json). |
| [pilot](pilot/) | First 12-ray preview. The original winding exposed an open chair side. This also preceded the trim and lamp pass. |
| [review](review/) | Revised 64-ray candidate in a scratch build before promotion. The timed study reloaded the promoted files. |
| [baseline](baseline/) | Incomplete preliminary series, stopped to move testing onto a separate invisible Windows desktop. Excluded from all reported timing statistics. |

The canonical primary runs live only in `original` and `study`. The A series preceded the runtime edits. The B and C series used the same final build. Capture JSON records include the resource list, actual GPU string, camera projections, colliders, full scene probe and image digests. The motion tests use normal animation. An individual gap record includes the submission time immediately before the gap. These values do not identify the underlying stall by themselves.

[Working edition receipt](working-edition.json) · [Validation](verification.json) · [Visual measurements](visual-check.json) · [PDF check](audit-check.json)
