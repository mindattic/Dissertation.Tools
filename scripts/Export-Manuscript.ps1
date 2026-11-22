#Requires -Version 5.1
<#
.SYNOPSIS
    Exports a manuscript through the shared MindAttic.Export library.

.DESCRIPTION
    Reads the project's export.json (named by academic.json, default export.json) and writes a
    versioned bundle "<fileBaseName> V<N>.*" plus description.txt and keywords.txt into its
    outputDirectory. MindAttic.Export archives the previous bundle into Archives\v<N>\ first
    (archive, never delete). With -Publish, Publish-Exports.ps1 then copies the new bundle into the
    project's exports\ folder and Pages article.

.EXAMPLE
    powershell -File Export-Manuscript.ps1 -ProjectRoot D:\Projects\MyThesis
    powershell -File Export-Manuscript.ps1 -ProjectRoot . -Formats pdf,docx -Publish
#>
param(
    [Parameter(Mandatory)][string]$ProjectRoot,
    [string]$Formats = '',
    [switch]$Publish
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Academic.Common.ps1')

$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$config = Get-AcademicConfig $ProjectRoot
$exportJson = Join-Path $ProjectRoot $config.export
if (-not (Test-Path -LiteralPath $exportJson)) { throw "Export definition not found: $exportJson" }
$cli = Find-MindAtticExportCli $ProjectRoot

$cliArgs = @('--config', $exportJson)
if ($Formats) { $cliArgs += @('--formats', $Formats) }
dotnet run --project $cli -c Release -v q -- @cliArgs
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

if ($Publish) {
    & (Join-Path $PSScriptRoot 'Publish-Exports.ps1') -ProjectRoot $ProjectRoot
    if (-not $?) { exit 1 }
}
exit 0
