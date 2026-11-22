#Requires -Version 5.1
<#
.SYNOPSIS
    Counts a manuscript's words by the Dissertation.Tools word-count rule.

.DESCRIPTION
    Whitespace-separated words in the chapter files, after removing LaTeX math ($$...$$, $...$,
    \[...\], \(...\)), fenced and inline code, HTML comments and processing instructions, and link
    and image targets (link text is kept). Body is the files matching academic.json's
    wordCount.body; total is every chapter file except wordCount.exclude. Prints a per-file table
    and both figures; never writes into the manuscript.

.EXAMPLE
    powershell -File Measure-Words.ps1 -ProjectRoot D:\Projects\MyThesis
#>
param(
    [Parameter(Mandatory)][string]$ProjectRoot,
    [switch]$Quiet
)

$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Academic.Common.ps1')

function Get-CountableText {
    param([string]$Text)
    $t = $Text -replace "`r", ''
    $t = [regex]::Replace($t, '(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$', ' ')    # fenced code
    $t = [regex]::Replace($t, '(?s)<!--.*?-->', ' ')                               # HTML comments
    $t = [regex]::Replace($t, '(?s)<\?.*?\?>', ' ')                                # processing instructions
    $t = [regex]::Replace($t, '(?s)\$\$.*?\$\$', ' ')                              # display math
    $t = [regex]::Replace($t, '(?s)\\\[.*?\\\]', ' ')
    $t = [regex]::Replace($t, '(?s)\\\(.*?\\\)', ' ')
    $t = [regex]::Replace($t, '(?<![\\$\w])\$(?=\S)[^$\n]*?(?<=\S)\$(?!\d)', ' ') # inline math
    $t = [regex]::Replace($t, '`[^`\n]*`', ' ')                                    # inline code
    $t = [regex]::Replace($t, '!?\[([^\]]*)\]\([^)]*\)', '$1')                     # link/image targets
    $t = [regex]::Replace($t, '(?m)^\s*\[[^\]]+\]:\s+\S.*$', ' ')                  # reference-style targets
    return $t
}

function Measure-TextWords {
    param([string]$Text)
    return @(($Text -split '\s+') | Where-Object { $_ -match '\w' }).Count
}

$ProjectRoot = (Resolve-Path -LiteralPath $ProjectRoot).Path
$config = Get-AcademicConfig $ProjectRoot
$wc = if ($config.PSObject.Properties['wordCount']) { $config.wordCount } else { [pscustomobject]@{} }
$chapterDir = Join-Path $ProjectRoot $(if ($wc.PSObject.Properties['chapters']) { $wc.chapters } else { 'chapters' })
$bodyPatterns = @(if ($wc.PSObject.Properties['body']) { $wc.body } else { '0[1-9]-*.md' })
$excludePatterns = @(if ($wc.PSObject.Properties['exclude']) { $wc.exclude } else { '*-references.md' })

$body = 0; $total = 0; $rows = @()
foreach ($file in Get-ChildItem -LiteralPath $chapterDir -Filter '*.md' -File | Sort-Object Name) {
    $excluded = [bool]($excludePatterns | Where-Object { $file.Name -like $_ })
    $inBody = -not $excluded -and [bool]($bodyPatterns | Where-Object { $file.Name -like $_ })
    $words = Measure-TextWords (Get-CountableText ([IO.File]::ReadAllText($file.FullName, [Text.Encoding]::UTF8)))
    if (-not $excluded) { $total += $words }
    if ($inBody) { $body += $words }
    $rows += [pscustomobject]@{
        File  = $file.Name
        Words = $words
        Part  = if ($excluded) { 'excluded' } elseif ($inBody) { 'body' } else { 'total only' }
    }
}

if (-not $Quiet) { $rows | Format-Table -AutoSize | Out-String | Write-Host }
Write-Host ("Body:  {0:N0} words ({1})" -f $body, ($bodyPatterns -join ', '))
Write-Host ("Total: {0:N0} words (all chapter files except {1})" -f $total, ($excludePatterns -join ', '))
Write-Host ("Counted {0:d MMMM yyyy}." -f (Get-Date))
if ($wc.PSObject.Properties['note'] -and $wc.note) { Write-Host $wc.note }
