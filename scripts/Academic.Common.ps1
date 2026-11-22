#Requires -Version 5.1
# Shared helpers for the Dissertation.Tools scripts. Dot-source it: . (Join-Path $PSScriptRoot 'Academic.Common.ps1')

function Read-AcademicJson {
    # Reads a JSON file that may carry whole-line // comments (export.json does); Windows PowerShell 5.1's
    # ConvertFrom-Json rejects comments, so they are dropped first.
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { throw "Not found: $Path" }
    $lines = Get-Content -LiteralPath $Path -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*//' }
    return ($lines -join "`n") | ConvertFrom-Json
}

function Get-AcademicGitRoot {
    # The nearest folder at or above $Path that holds .git; $Path itself when there is none.
    param([Parameter(Mandatory)][string]$Path)
    $dir = (Resolve-Path -LiteralPath $Path).Path
    while ($dir) {
        if (Test-Path -LiteralPath (Join-Path $dir '.git')) { return $dir }
        $parent = Split-Path $dir -Parent
        if (-not $parent -or $parent -eq $dir) { break }
        $dir = $parent
    }
    return (Resolve-Path -LiteralPath $Path).Path
}

function Get-AcademicConfig {
    # Loads <project>\academic.json, or the defaults when a project has none.
    param([Parameter(Mandatory)][string]$ProjectRoot)
    $path = Join-Path $ProjectRoot 'academic.json'
    $config = if (Test-Path -LiteralPath $path) { Read-AcademicJson $path } else { [pscustomobject]@{} }
    if (-not $config.PSObject.Properties['export']) { $config | Add-Member export 'export.json' }
    return $config
}

function Find-MindAtticExportCli {
    # MindAttic.Export's CLI project: $env:MINDATTIC_EXPORT, else ..\MindAttic.Export beside the git root.
    param([Parameter(Mandatory)][string]$ProjectRoot)
    if ($env:MINDATTIC_EXPORT) {
        $cli = $env:MINDATTIC_EXPORT
    } else {
        $gitRoot = Get-AcademicGitRoot $ProjectRoot
        $cli = Join-Path (Split-Path $gitRoot -Parent) 'MindAttic.Export\MindAttic.Export.Cli'
    }
    if (-not (Test-Path -LiteralPath $cli)) { throw "MindAttic.Export not found beside this repo: $cli" }
    return $cli
}
