#Requires -Version 5.1
<#
.SYNOPSIS
    Copies the newest export bundle into the project's exports\ folder and its Pages article.

.DESCRIPTION
    Finds the highest "<fileBaseName> V<N>.<ext>" in export.json's outputDirectory and copies each of
    academic.json's publish.formats to <publish.directory>\<publish.name>.<ext> (no version suffix),
    and the .md also to publish.pages when set. Never edits an export; never touches the archive.
    Then replaces the paper's PDF on www.mindattic.com/dissertations/ (old file deleted, new one
    uploaded and size-checked) so the site always carries the newest export; -NoWeb skips that.
    publish.webName overrides the remote name; publish.webReplaces lists old remote names to delete.

.EXAMPLE
    powershell -File Publish-Exports.ps1 -ProjectRoot D:\Projects\MyThesis
#>
param([Parameter(Mandatory)][string]$ProjectRoot, [switch]$NoWeb)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Academic.Common.ps1')

$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$config = Get-AcademicConfig $ProjectRoot
if (-not $config.PSObject.Properties['publish']) { throw "academic.json has no 'publish' section: $ProjectRoot" }
$publish = $config.publish
$export = Read-AcademicJson (Join-Path $ProjectRoot $config.export)

$outDir = $export.outputDirectory
if (-not [IO.Path]::IsPathRooted($outDir)) { $outDir = Join-Path $ProjectRoot $outDir }
$base = $export.fileBaseName
$pattern = '^' + [regex]::Escape($base) + ' V(\d+)\.'
$newest = Get-ChildItem -LiteralPath $outDir -File |
    Where-Object { $_.Name -match $pattern } |
    ForEach-Object { [int]([regex]::Match($_.Name, $pattern).Groups[1].Value) } |
    Sort-Object -Descending | Select-Object -First 1
if ($null -eq $newest) { throw "No '$base V<N>.*' bundle in $outDir; export first." }

$destDir = Join-Path $ProjectRoot $publish.directory
New-Item -ItemType Directory -Force -Path $destDir | Out-Null
$copied = @()
foreach ($ext in $publish.formats) {
    $src = Join-Path $outDir "$base V$newest.$ext"
    if (-not (Test-Path -LiteralPath $src)) { Write-Warning "Not in bundle V${newest}: $src"; continue }
    $dest = Join-Path $destDir "$($publish.name).$ext"
    Copy-Item -LiteralPath $src -Destination $dest -Force
    Write-Host "V$newest -> $dest"
    $copied += $ext
    if ($ext -eq 'md' -and $publish.PSObject.Properties['pages'] -and $publish.pages) {
        $pages = Join-Path $ProjectRoot $publish.pages
        New-Item -ItemType Directory -Force -Path (Split-Path $pages -Parent) | Out-Null
        Copy-Item -LiteralPath $src -Destination $pages -Force
        Write-Host "V$newest -> $pages"
    }
}

# Give the Pages copy a download line to the other formats just copied into exports\; the exports\
# copy itself is left as the plain manuscript.
if (($copied -contains 'md') -and $publish.PSObject.Properties['pages'] -and $publish.pages) {
    $downloadExts = $copied | Where-Object { $_ -ne 'md' }
    if ($downloadExts.Count -gt 0) {
        $rawBase = Get-AcademicGitHubRawBase $ProjectRoot
        if ($rawBase) {
            $labels = @{ pdf = 'PDF'; docx = 'Word'; epub = 'ePub'; txt = 'Plain text' }
            $links = $downloadExts | ForEach-Object {
                $label = if ($labels.ContainsKey($_)) { $labels[$_] } else { $_.ToUpper() }
                $fileName = "$($publish.name).$_"
                $url = "$rawBase/$($publish.directory)/$([uri]::EscapeDataString($fileName))"
                "[$label]($url)"
            }
            $downloadsLine = "**Download:** " + ($links -join ' &middot; ')
            $pages = Join-Path $ProjectRoot $publish.pages
            $lines = Get-Content -LiteralPath $pages -Encoding UTF8
            $lines = @($lines[0], '', $downloadsLine) + $lines[1..($lines.Count - 1)]
            Set-Content -LiteralPath $pages -Value $lines -Encoding UTF8
            Write-Host "Downloads line -> $pages"
        } else {
            Write-Warning "No GitHub origin found; skipped the Pages downloads line."
        }
    }
}

# Replace the published PDF on the website with this version (owner request 2026-12-11).
if (-not $NoWeb -and ($copied -contains 'pdf')) {
    $pdf = Join-Path $destDir "$($publish.name).pdf"
    $webName = if ($publish.PSObject.Properties['webName'] -and $publish.webName) { $publish.webName } else { "$($publish.name).pdf" }
    $old = @(); if ($publish.PSObject.Properties['webReplaces']) { $old = @($publish.webReplaces) }
    & node (Join-Path $PSScriptRoot 'publish-web.js') $pdf $webName @old
    if ($LASTEXITCODE -ne 0) { throw "Web publish failed for $webName (exit $LASTEXITCODE); the site still has the previous version." }
    $url = 'https://www.mindattic.com/dissertations/' + [uri]::EscapeDataString($webName)
    try {
        $head = Invoke-WebRequest -Uri $url -Method Head -UseBasicParsing
        $len = [long]$head.Headers['Content-Length']
        if ($len -ne (Get-Item -LiteralPath $pdf).Length) { Write-Warning "Live size $len differs from local; a cache may still hold the old copy: $url" }
        else { Write-Host "V$newest live -> $url" }
    } catch { Write-Warning "Uploaded, but the live check failed: $url ($($_.Exception.Message))" }
}
