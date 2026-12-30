import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
const dir='artifacts/phase2b2';
const read=file=>JSON.parse(fs.readFileSync(dir+'/'+file,'utf8').replace(/^\uFEFF/,''));
const runtime=read('runtime-optimized.json'),alignment=read('alignment.json'),verification=read('verification.json');
const performance=read('performance/results.json'),assessment=read('performance/assessment.json'),source=read('authored-geometry.json');
const original=performance.runs.filter(r=>r.variant==='original'),authored=performance.runs.filter(r=>r.variant==='authored');
if(original.length!==3||authored.length!==3)throw new Error('Six matched minute runs are required');
const mib=n=>(n/1048576).toFixed(2)+' MiB',mb=n=>(n/1e6).toFixed(3)+' MB';
const rows=performance.runs.map(r=>{const b=r.benchmark,f=b.frameMs;return `| ${r.variant} ${r.round} | ${(b.elapsedMs/1000).toFixed(3)} | ${f.samples} | ${f.median.toFixed(2)} | ${f.p95.toFixed(2)} | ${f.p99.toFixed(2)} | ${b.gaps.over33_3ms} | ${b.gpuMs?.median.toFixed(3)??'unavailable'} |`;});
const timing=['| Variant / run | Seconds | Frames | Median ms | p95 ms | p99 ms | Gaps >33.3 ms | GPU median ms |',
  '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |',...rows].join('\n');
const old=original[0],now=authored[0];
const comparison=`| Camera D measure | Original | Authored |\n| --- | ---: | ---: |\n`+
  `| Submitted triangles | ${old.benchmark.triangles.toLocaleString('en')} | ${now.benchmark.triangles.toLocaleString('en')} |\n`+
  `| Main render draw calls | ${old.benchmark.drawCalls} | ${now.benchmark.drawCalls} |\n`+
  `| Renderer resident textures | ${old.benchmark.textures} | ${now.benchmark.textures} |\n`+
  `| Material texture estimate | ${mib(old.scene.resources.estimatedTextureBytes)} | ${mib(now.scene.resources.estimatedTextureBytes)} |\n`+
  `| Additional asset download | 0 | ${mb(runtime.glbBytes)} |\n`+
  `| Embedded texture download | 0 | ${mb(runtime.embeddedTextureBytes)} |`;
const walk=base=>fs.readdirSync(base,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(base,e.name)):[path.join(base,e.name)]);
const bundle=walk('dist').map(file=>({file:file.replaceAll('\\','/'),bytes:fs.statSync(file).size}));
if(bundle.some(x=>/\.blend\d?$|\.exr$|\/blender\//i.test(x.file)))throw new Error('Authoring content leaked into the production bundle');
const hash=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
if(hash('public/assets/fireplace/fireplace-v1.glb')!==hash('dist/assets/fireplace/fireplace-v1.glb'))throw new Error('Production asset differs from the verified export');
fs.writeFileSync(dir+'/bundle-verification.json',JSON.stringify({pass:true,fireplaceSha256:hash('public/assets/fireplace/fireplace-v1.glb'),files:bundle},null,2)+'\n');
const landmarks=alignment.profiles[0].landmarks.map(p=>`| ${p.name} | ${p.blenderPixel.map(v=>v.toFixed(4)).join(', ')} | ${p.errorPixels.toFixed(6)} | ${p.measuredReferenceErrorPixels.toFixed(4)} |`).join('\n');
const report=`# Phase 2B.2 - authored fireplace verification

${assessment.milestoneFinding}

## Deliverables

| Deliverable | File |
| --- | --- |
| Preserved original master | [winter-cafe-master.blend](../../blender/baselines/phase2b1/winter-cafe-master.blend) |
| New editable master | [fireplace-authored.blend](../../blender/authored/phase2b2/fireplace-authored.blend) |
| Optimized runtime working file | [fireplace-runtime.blend](../../blender/authored/phase2b2/fireplace-runtime.blend) |
| Browser asset | [fireplace-v1.glb](../../public/assets/fireplace/fireplace-v1.glb) |
| Original Camera D | [Original Three.js](original-D-1440x900.png) |
| Revised Camera D | [Authored Three.js](three-D-1440x900.png) |
| Browser before/after | [Matched comparison](comparison-D-1440x900.png) |
| Cycles 1440 x 900 | [Comparison still](cycles-D-1440x900.png) |
| Cycles 1920 x 1080 | [Cinematic reference](cycles-D-1920x1080.png) |
| Cycles detail | [1600 x 1200 close-up](cycles-Detail-1600x1200.png) |
| Entrance A | [Cycles](cycles-A-1440x900.png) / [Three.js](three-A-1440x900.png) / [original](original-A-1440x900.png) |
| Alignment overlay | [1440 x 900](overlay-D-1440x900.png) / [1920 x 1080](overlay-D-1920x1080.png) / [2560 x 1080](overlay-D-2560x1080.png) |
| Ultrawide reference | [Cycles](cycles-D-2560x1080.png) / [Three.js](three-D-2560x1080.png) |
| Technical audit | [Phase 2B.2 PDF](../../Winter-Cafe-Technical-Audit-Phase-2B.2.pdf) |

Scripts and complete commands are in [the authoring guide](../../blender/phase2b2/README.md). Blender binaries/source maps are deliberately outside the browser bundle and ignored by Git; back them up separately.

## Reconstruction and visual review

The editable fireplace contains ${source.objects} mesh objects and ${source.triangles.toLocaleString('en')} triangles. It adds coursed limestone, beveled molding and slabs, an actual recessed brick firebox, solid mortar backing, soot, forged iron, brass, five split logs, end checks, growth rings, bark, char, embers and ash. The 3.15 x 0.96 m hearth and existing sign/finial anchors remain fixed. Only fireplace source objects are hidden; all surrounding geometry remains original.

Preview review rejected overly regular procedural wood grain and excessive interior illumination. CC0 photographed bark/timber detail, heat-darkening, stronger soot and lower firelight improved the next preview. A stationary volume flame study replaced flat ribbons in Cycles. Browser inspection then isolated a triangulated shading artifact to pre-decimation brick normals; flat geometric brick-face normals corrected it. The evidence directory retains previews and diagnostic comparisons. Final stills were visually inspected at D, A and the detail view. The room and original runtime flame shader remain visibly simpler than the authored fireplace.

## Materials and device selection

Rob Tuytel's [Bark Brown 01](https://polyhaven.com/a/bark_brown_01) and [Rough Wood](https://polyhaven.com/a/rough_wood) are used under [CC0](https://polyhaven.com/license). Eight downloaded source maps have [recorded URLs, sizes and checksums](external-sources.json). All geometry and the remaining node graphs are original project work. No external runtime service is needed.

Blender 5.3.1 successfully rendered on CPU, Intel Arc/oneAPI, RTX 4080 Laptop/CUDA and RTX 4080 Laptop/OptiX. Two original-scene 480 x 300 / 16-sample renders per backend selected CUDA by the warm result: 2.196 s, versus OptiX 2.430 s, oneAPI 3.107 s and CPU 4.298 s. [Device records](devices/selected.json) include cold times and device identities. This small local comparison is not a general hardware ranking. Final Cycles references use denoising, 0.006 adaptive threshold and 128-256 maximum samples.

## Runtime asset

The isolated GLB contains **${runtime.triangles.toLocaleString('en')} triangles**, 11 material primitives and 34 embedded images. Download size is **${mb(runtime.glbBytes)}**, including **${mb(runtime.embeddedTextureBytes)}** of encoded images. There are no separate texture downloads. Texture tiles are 256-1024 px; the image-storage estimate is **${mib(runtime.estimatedImageRgbaMipBytes)}**. Runtime JPEG normal/data maps trade some fidelity for size; lossless bakes remain in Blender development files. GPU-compressed KTX2 is not implemented for this asset.

The 26 replaced source meshes contain 1,776 triangles; the retained original sign adds two. The authored source has 49,876 triangles, reduced by 48.3% for the runtime export. Whole-view submitted counts below also include the unchanged room and runtime effects.

UV0 retains physical tiling; UV1 carries finite-distance contact AO. Vertex tints preserve stone variation and soot. AssetLibrary loads a validated fireplace-only asset, compacts only its labelled global instances, hides 26 original meshes and keeps the sign plus all 79 colliders. Failed loading preserves the original frame. Shared resources are library-owned and released/disposed with the world. The existing animated fire is retained with a small height adjustment and localized shadowed illumination.

${comparison}

Texture objects may share a single image/upload allocation. Material storage estimates deduplicate that state, assume RGBA8 plus mipmaps, and exclude environment/render targets, shadow maps and driver overhead. Renderer resident texture counts include those render resources. Resident fallback resources are retained intentionally. Counts above come from matched steady Camera D frames, not initial shadow-map rendering.

## Camera alignment

The original world and projection matrices are the source of truth. Camera D remains at (-1.73, 1.14, -3.45), targeting (0.55, 1.04, -5.34), with 67-degree vertical FOV and 0.055 / 90 m clips. Blender uses vertical 24 mm sensor fit and an 18.130022 mm lens. Source coordinates convert once with (x, y, z) -> (x, -z, y); the GLB exporter converts back once. Runtime placement is identity, in metres.

| Landmark | Blender pixel, upper-left | Exact Three.js difference, px | Rounded reference difference, px |
| --- | --- | ---: | ---: |
${landmarks}

Maximum exact discrepancy across 1440 x 900, 1920 x 1080 and 2560 x 1080: **${alignment.maximumProjectionErrorPixels.toFixed(6)} px**. Both reimported GLB finial anchors match the authored mesh origins with zero reported positional discrepancy. All supplied rounded references remain within 2 px. Wide formats preserve vertical FOV and add lateral context. The test is geometry-derived projection verification, not automated pixel feature recognition. Lighting and materials intentionally differ. [Alignment JSON](alignment.json), [actual browser profiles](browser-profiles.json), [interaction/camera record](browser-verification.json).

## Matched performance

${performance.protocol}

Browser: ${performance.browser}. WebGL device: ${now.state.gpu}. CPU: ${performance.cpu}. The browser device differs from the chosen Cycles device. Runs use fresh contexts, alternate order and wait for asset settlement and seating before warmup. No Blender render or other browser test ran during these six measurements; ordinary desktop background activity was not disabled.

${timing}

${assessment.paragraphs.join('\n\n')}

**Finding:** ${assessment.performanceFinding}

[Raw six-run results](performance/results.json) retain frame distributions, GPU query distributions, CPU submission statistics, long-gap records, long tasks, hardware, camera matrices and resource counts. [Investigation](performance/assessment.json) records the interpretation and qualifications. GPU timing uses asynchronous EXT_disjoint_timer_query_webgl2; CPU submission time is not GPU duration, and frame interval includes browser/display scheduling.

The supplementary [cached-shadow profile](performance/diagnostics/cached-shadow.json) and [shadow-disabled profile](performance/diagnostics/shadow-disabled.json) retain their CPU profiles alongside the JSON. Long-task observers and CPU sampling include warmup as well as the measured period; they provide diagnostic context, not precise attribution of every long frame. The shadow was retained because removing it did not eliminate the tail spikes and would weaken occlusion of firelight by solid surfaces.

## Verification and preservation

- ${verification.unitTests} unit tests passed, including batch restoration, invalid/pending assets, duration-based timing and existing physics/scheduler tests.
- ${verification.browserTests} browser tests passed with zero failed, skipped or flaky cases. They include the full walk/seating circuit, D sit/suspend/resume/stand, real input, reduced motion, exact D matrices, unchanged colliders, fallback image equivalence and actual GLB/PBR/disposal behavior.
- Five additional motion-enabled [D recovery cycles](recovery-five-cycles.json) passed: zero suspended draws/animation advance, zero first-resume simulation delta, unchanged camera, safe standing and stable resident geometry/texture counts.
- TypeScript and the final production build passed. [Bundle verification](bundle-verification.json) confirms identical public/dist GLB hashes and no Blender/source files in production output.
- All 67 archived source/baseline evidence files still match [their original SHA-256 records](baseline-preservation.json). Neither Phase 2B.1 master nor its comparison artifacts were regenerated.

[Unit output](unit-tests.txt), [browser results](browser/reports/browser-results.json), [verification summary](verification.json).

## Remaining limits and next steps

${assessment.remainingLimitations}

The final stills are useful architectural references, but the untouched furniture and room retain their existing procedural appearance. The flame study is stationary, not a physical combustion simulation. WebGL does not reproduce Cycles GI or reflections exactly. The asset is optimized for the current desktop target, not validated on mobile or low-end hardware. The next planned artistic work is furniture/surrounding detail; a separate measured optimization pass can evaluate KTX2, material consolidation and further LOD work. Preserve the original and named authored masters before future edits.
`;
fs.writeFileSync(dir+'/REPORT.md',report);
fs.writeFileSync('PHASE2B2.md',`# Phase 2B.2 - authored limestone fireplace\n\n${assessment.milestoneFinding}\n\nThe fireplace is reconstructed in a separate Blender scene and integrated through AssetLibrary. The room layout, original Camera D, 79 colliders and archived Phase 2B.1 master/evidence remain intact. The original procedural fireplace remains a verified load-failure fallback.\n\nThe optimized asset has **${runtime.triangles.toLocaleString('en')} triangles**, 11 material primitives and a **${mb(runtime.glbBytes)}** GLB. The maximum camera projection difference is approximately **${alignment.maximumProjectionErrorPixels.toFixed(6)} px** across three aspect ratios. Final checks: **20 unit tests, 19 browser tests, TypeScript and production build passed**.\n\n## References and deliverables\n\n- [Complete technical/evidence report](artifacts/phase2b2/REPORT.md)\n- [Blender authoring and round-trip commands](blender/phase2b2/README.md)\n- [Phase 2B.2 technical audit](Winter-Cafe-Technical-Audit-Phase-2B.2.pdf)\n- [Cycles Camera D](artifacts/phase2b2/cycles-D-1440x900.png), [cinematic 1920 x 1080](artifacts/phase2b2/cycles-D-1920x1080.png), [detail](artifacts/phase2b2/cycles-Detail-1600x1200.png), [entrance A](artifacts/phase2b2/cycles-A-1440x900.png)\n- [Browser before/after](artifacts/phase2b2/comparison-D-1440x900.png), [alignment overlay](artifacts/phase2b2/overlay-D-1440x900.png)\n- [Authored master](blender/authored/phase2b2/fireplace-authored.blend), [preserved baseline](blender/baselines/phase2b1/winter-cafe-master.blend), [runtime GLB](public/assets/fireplace/fireplace-v1.glb)\n\n## Measured performance\n\n${timing}\n\n${assessment.performanceFinding}\n\n${assessment.remainingLimitations}\n`);
console.log('Generated milestone record, evidence report and production-bundle verification.');
