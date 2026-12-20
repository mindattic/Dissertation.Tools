#Requires -Version 5.1
<#
.SYNOPSIS
    Nightly growth for every MindAttic manuscript (owner request 2026-12-11; DT-T32).

.DESCRIPTION
    Run by the Windows scheduled task "MindAttic-Dissertation-Nightly" at 03:00. Two headless
    Claude Code sessions, one after the other:
      1. Research, in Dissertation.Tools: verify the open leads in SCRATCHPAD.md (Synthetic Exchange
         Theory first), find new evidence, add dated entries with verification levels, commit (DT-T32).
      2. Growth, in tonight's manuscript: integrate the verified findings that bear on it, under the
         writing standard in DESIGN.md (DT-T30), research notes and ledger updated, export with
         -Publish (older versions are archived in exports/bundles/Archives by MindAttic.Export),
         commit and push under the manuscript's standing ticket.
    Rotation: Synthetic Exchange Theory every other night; the others in turn on the rest.
    Logs: D:\Projects\MindAttic\wakeup-logs\Dissertation.Nightly\<date>-<stage>.log

.EXAMPLE
    powershell -File Invoke-NightlyGrowth.ps1            run tonight's rotation now
    powershell -File Invoke-NightlyGrowth.ps1 -Paper SET  run one manuscript
    powershell -File Invoke-NightlyGrowth.ps1 -DryRun     print what would run
#>
param([string]$Paper = '', [switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = 'D:\Projects\MindAttic'
$tools = Join-Path $root 'Dissertation.Tools'
$papers = [ordered]@{
    SET  = @{ Dir = 'Dissertation.SyntheticExchangeTheory';    Ticket = 'SET-T115' }
    EAS  = @{ Dir = 'Dissertation.ElenchusAtScale';            Ticket = 'DEAS-T52' }
    NHA  = @{ Dir = 'Dissertation.NestedHierarchyAbstraction'; Ticket = 'DNHA-T65' }
    BOV  = @{ Dir = 'Dissertation.BrevityOverVerbosity';       Ticket = 'RTB-T305' }
    LFAM = @{ Dir = 'Dissertation.LeaseFencedAgentMesh';       Ticket = 'DIS-T15' }
}
if (-not $Paper) {
    $day = [int]((Get-Date).Date - [datetime]'2026-12-12').TotalDays
    $others = @('EAS', 'NHA', 'BOV', 'LFAM')
    $Paper = if ($day % 2 -eq 0) { 'SET' } else { $others[([math]::Floor($day / 2)) % $others.Count] }
}
$p = $papers[$Paper]; if (-not $p) { throw "Unknown paper '$Paper' (one of $($papers.Keys -join ', '))." }
$paperDir = Join-Path $root $p.Dir
$logDir = Join-Path $root 'wakeup-logs\Dissertation.Nightly'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$stamp = Get-Date -Format 'yyyy-MM-dd'

$standard = 'Follow the writing standard in D:\Projects\MindAttic\Dissertation.Tools\DESIGN.md ("Writing standard" and "Verification"; if the section is missing: pure academia, factual not dry, interest only where the evidence earns it, evidence for and against at equal weight, no conclusion the cited research does not support - otherwise a hypothesis - and full APA 7 citations with confirmed DOIs only). Never present an unopened source as checked.'

$research = @"
Nightly research for the MindAttic manuscripts ($stamp). Work only in D:\Projects\MindAttic\Dissertation.Tools.
1. Read SCRATCHPAD.md. Synthetic Exchange Theory (section 0) comes first.
2. Take up to 6 open leads (unchecked sources, open questions), SET's first. For each, search the web and open the best available page (Europe PMC, OpenAlex, Crossref, ERIC, Semantic Scholar, author PDFs). Record what it actually establishes, at the level you actually read it.
3. Look for up to 4 new sources that bear on any paper's open questions, again SET first.
4. Add dated entries to SCRATCHPAD.md: correct or settle the leads you checked (strike through, never delete), add new findings with full APA 7 reference, verification level, URL read, and which papers they serve; mark cross-paper ideas as hypotheses.
5. git add SCRATCHPAD.md, commit with a subject ending "(DT-T32)", push.
$standard
End with a report under 150 words: leads settled, findings added, anything that contradicts a paper's current text.
"@

$ticketLine = if ($p.Ticket) { "6. git add the changed files by path, commit with a subject ending ""($($p.Ticket))"", and push." } else { '6. Do not commit: this repo is not in the ticket database yet. Leave the changes for the owner.' }
$growth = @"
Nightly growth of the manuscript in this repo ($($p.Dir), $stamp).
1. Read README.md, the chapters, the research notes, the ledger appendix, and D:\Projects\MindAttic\Dissertation.Tools\SCRATCHPAD.md (newest entries first).
2. Pick the verified findings (levels recorded in the pad) that bear on this manuscript and are not yet in it. If none, research one open question of this manuscript yourself (web search, open the source, record its level) instead.
3. Integrate them: add the reference, its ledger level and a research-note entry; revise the chapter text they bear on. A finding that weakens a claim is integrated as readily as one that supports it. Change no claim beyond what the evidence supports.
4. Add a dated line to the ledger appendix's latest "checks" section describing tonight's pass.
5. Run: powershell -File scripts\export.ps1 -Publish   (previous versions are archived automatically).
$ticketLine
$standard
End with a report under 150 words: what was added or changed, sources and levels, export version, commit sha.
"@

$allowed = 'Read,Write,Edit,Glob,Grep,WebSearch,WebFetch,Bash(powershell -File scripts\export.ps1*),Bash(git add*),Bash(git commit*),Bash(git push*),Bash(git status*),Bash(git diff*),Bash(git log*)'
function Invoke-Stage($name, $dir, $prompt, $extraDirs) {
    $log = Join-Path $logDir "$stamp-$name.log"
    $cliArgs = @('-p', $prompt, '--permission-mode', 'acceptEdits', '--allowedTools', $allowed)
    foreach ($d in $extraDirs) { $cliArgs += @('--add-dir', $d) }
    if ($DryRun) { Write-Host "[$name] in $dir -> $log"; Write-Host $prompt; return }
    "=== $name $(Get-Date -Format s) in $dir ===" | Add-Content -LiteralPath $log -Encoding utf8
    Push-Location $dir
    try { & claude @cliArgs 2>&1 | Out-File -FilePath $log -Append -Encoding utf8; "--- exit $LASTEXITCODE ---" | Add-Content -LiteralPath $log -Encoding utf8 }
    finally { Pop-Location }
}

Invoke-Stage 'research' $tools $research @()
Invoke-Stage "growth-$Paper" $paperDir $growth @($tools)
