$ErrorActionPreference = 'Stop'
$repo = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$destination = Join-Path $repo 'blender/authored/phase2b2/sources'
New-Item -ItemType Directory -Force -Path $destination | Out-Null
$records = @()
foreach ($asset in @('bark_brown_01', 'rough_wood')) {
    $metadata = Invoke-RestMethod -Uri "https://api.polyhaven.com/files/$asset"
    $info = Invoke-RestMethod -Uri "https://api.polyhaven.com/info/$asset"
    $info | ConvertTo-Json -Depth 12 | Set-Content -Encoding UTF8 (Join-Path $destination "$asset-info.json")
    foreach ($map in @('Diffuse', 'nor_gl', 'Rough', 'Displacement')) {
        $format = if ($map -eq 'Diffuse' -or $map -eq 'Rough') {'jpg'} else {'png'}
        $file = $metadata.$map.'2k'.$format
        if (-not $file.url) { throw "Missing texture: $asset / $map" }
        $path = Join-Path $destination ([System.IO.Path]::GetFileName([uri]$file.url))
        if (-not (Test-Path -LiteralPath $path)) { Invoke-WebRequest -Uri $file.url -OutFile $path -UseBasicParsing }
        $actual = (Get-FileHash -LiteralPath $path -Algorithm MD5).Hash.ToLowerInvariant()
        if ($actual -ne $file.md5) { throw "Download checksum mismatch: $path" }
        $records += [ordered]@{asset=$asset; map=$map; url=$file.url; file=[System.IO.Path]::GetFileName($path); bytes=(Get-Item -LiteralPath $path).Length; sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant(); license='CC0-1.0'; source="https://polyhaven.com/a/$asset"}
    }
}
$records | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 (Join-Path $repo 'artifacts/phase2b2/external-sources.json')
Write-Output "Downloaded and verified $($records.Count) CC0 source maps."
