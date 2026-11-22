#Requires -Version 5.1
<#
.SYNOPSIS
    Scaffolds a new manuscript from the Dissertation.Tools template.

.DESCRIPTION
    Copies template\ into -Path (the project root), filling {{TITLE}}, {{SUBTITLE}}, {{FILE_BASE_NAME}},
    {{SLUG}}, {{AUTHOR}} and {{DATE}}. The .github\workflows\docs.yml caller goes to the git root above
    -Path, not the project root. An existing file is never overwritten: it is reported and skipped.

.EXAMPLE
    cd D:\Projects\MyThesis
    powershell -File ..\Dissertation.Tools\scripts\New-AcademicProject.ps1 -Path dissertation -Title "My Thesis" -FileBaseName THESIS -Author "A. Author"
#>
param(
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$Title,
    [Parameter(Mandatory)][string]$FileBaseName,
    [Parameter(Mandatory)][string]$Author,
    [string]$Subtitle = ''
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Academic.Common.ps1')

$template = Join-Path (Split-Path $PSScriptRoot -Parent) 'template'
New-Item -ItemType Directory -Force -Path $Path | Out-Null
$projectRoot = (Resolve-Path -LiteralPath $Path).Path
$gitRoot = Get-AcademicGitRoot $projectRoot
$slug = (($Title.ToLowerInvariant() -replace '[^a-z0-9]+', '-').Trim('-'))
$tokens = [ordered]@{
    '{{TITLE}}'          = $Title
    '{{SUBTITLE}}'       = $Subtitle
    '{{FILE_BASE_NAME}}' = $FileBaseName
    '{{SLUG}}'           = $slug
    '{{AUTHOR}}'         = $Author
    '{{DATE}}'           = (Get-Date -Format 'yyyy-MM-dd')
}
$utf8 = New-Object System.Text.UTF8Encoding($false)

foreach ($src in Get-ChildItem -LiteralPath $template -Recurse -File -Force) {
    $rel = $src.FullName.Substring($template.Length).TrimStart('\', '/')
    $root = if ($rel -like '.github*') { $gitRoot } else { $projectRoot }
    $dest = Join-Path $root $rel
    if (Test-Path -LiteralPath $dest) { Write-Host "kept     $dest"; continue }
    New-Item -ItemType Directory -Force -Path (Split-Path $dest -Parent) | Out-Null
    $text = [IO.File]::ReadAllText($src.FullName, [Text.Encoding]::UTF8)
    foreach ($k in $tokens.Keys) { $text = $text.Replace($k, $tokens[$k]) }
    [IO.File]::WriteAllText($dest, $text, $utf8)
    Write-Host "created  $dest"
}
