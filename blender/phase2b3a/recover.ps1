# Run from the repository root, only when the recovered source is missing.
$ErrorActionPreference='Stop'
$root=(Get-Location).Path
$base='blender/authored/phase2b3a'
if(Test-Path "$base/recovered-2B2.blend"){throw 'Recovered baseline already exists. Use it or choose a clean checkout.'}
$work='.local/recover'
if(Test-Path "$work/blender/generated"){throw 'Use a clean recovery workspace.'}
New-Item -ItemType Directory -Force "$work/artifacts/phase2b2/devices",$base,'artifacts/phase2b3a' | Out-Null
Copy-Item -Recurse src "$work/"
New-Item -ItemType Directory -Force "$work/blender" | Out-Null
Copy-Item blender/scene.py,blender/pipeline.mjs,blender/export.ts,blender/export.html,blender/landmarks.json "$work/blender"
Copy-Item -Recurse blender/phase2b2 "$work/blender"
Copy-Item package.json "$work/"
Copy-Item artifacts/phase2b2/original-cameras.json "$work/artifacts/phase2b2"
Copy-Item artifacts/phase2b2/devices/selected.json "$work/artifacts/phase2b2/devices"
Push-Location $work
try {
    node.exe blender/pipeline.mjs export
    if($LASTEXITCODE){throw 'Browser export failed'}
    node.exe blender/pipeline.mjs build
    if($LASTEXITCODE){throw 'Master build failed'}
    New-Item -ItemType Directory -Force blender/baselines | Out-Null
    Copy-Item -Recurse blender/generated blender/baselines/phase2b1
    node.exe blender/phase2b2/run.mjs author
    if($LASTEXITCODE){throw 'Authoring failed'}
    $geometry=Get-Content -Raw artifacts/phase2b2/authored-geometry.json | ConvertFrom-Json
    if($geometry.objects -ne 413 -or $geometry.triangles -ne 49876){throw 'Unexpected fireplace geometry'}
    Copy-Item blender/authored/phase2b2/fireplace-authored.blend "$root/$base/recovered-2B2.blend"
} finally {Pop-Location}
