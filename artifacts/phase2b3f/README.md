# Phase 2B.3F · Evidence index

[Read the findings](../../PHASE2B3F.md) · [Illustrated review](../../Winter-Cafe-Technical-Audit-Phase-2B.3F.pdf) · [Machine-readable review](../../Winter-Cafe-Technical-Audit-Phase-2B.3F.json) · [Reproduction](../../blender/phase2b3f/README.md)

## Which files support the release decision?

| Evidence | Scope |
| --- | --- |
| [Build](build.json) · [Display](display.json) · [AC and standby](power.json) | Hashes for 48 files and conditions for the principal trials |
| [Startup](boot/) | Three rounds, two implementations, six navigation conditions. Chromium reports byte sizes and timings for individual resources. The two batches use separate process launches. |
| [Primary](primary/) | 24 one-minute trials of the five settings. The second field in a filename is the pose or walking route. |
| [720](720/) · [1080](1080/) · [1440](1440/) | 38 shorter viewport checks. The 1440 directory is 2560 × 1440. The primary viewport is 1440 × 900. |
| [Long session](endurance/soak.json) | One live session, 30 minutes at Camera D with a 30 FPS target |
| [Returns](repeat/lifecycle.json) · [Native visibility](native/hidden.json) | Twelve warmed cycles, manual suspension and a real hidden tab |
| [Visual comparisons](visual/) · [Live](live/) · [Entrance](sequence/) | The held poses, separate motion samples and the shaped loading sequence. The marks in sequence.json accompany the images. Do not use capture times for the startup chart. |
| [3E features](cost-A/) · [Progressive features](cost-B/) | Five-second control and intervention pairs. Each intervention has a neighbouring control on each side. |
| [Balanced trace](trace/) · [Automatic trace](trace-auto/) | Independent two-pass walks. The second in each pair records a trace. Compressed event records contain timing, name and thread identifiers. |
| [Tests](verification.json) · [Contacts](visual/supports.json) · [PDF proof](audit-check.json) | Application and asset checks, physical validation, page count and final PDF digest |

The first field in a trial name uses **A** for live 3E, **B** for fixed Balanced, **C** for Automatic and **D/E** for 30/24 FPS seated. **L/H/U** select Low, High and Ultra. See [the main qualification](qualification.json) for the 68 original per-trial records. Use the 24 rows in group `primary` for the main comparison. The same file also contains four short smoke checks, 38 viewport checks and the two Balanced diagnostic walks. Do not pool these groups.

## Supplemental and exploratory data

- [Before editing](preflight/) contains the original releases and the source frame used to make the entrance poster. [Prior probes](prior/) and [pilot](pilot/) document early instrumentation, including an observer that sometimes finished before the last shader variant. Only [boot](boot/) supports the reported startup medians.
- [Smoke](smoke/) is a short initial harness check. [Lifecycle](lifecycle/) and [returns](returns/) include earlier visibility and cache experiments. Automation kept focus in a background tab. Use the real hidden interval from [native](native/) and compare warmed caches in [repeat](repeat/).
- [Initial launcher](launcher/initial/smoke/) and [confirmed launcher](launcher/verified/qualification.json) each represent eight ten-second runs on this same computer. Both were excluded from the primary hardware results. The latter checks the separated processor model and browser activity fields. The CPU name for the original reports comes from recorded startup data. The raw main-thread counters were preserved.
- Use separate local directories for new measurements. The browser bundle has no dependency on any of these files. The companion JSON uses milliseconds and bytes unless a field names another unit.
