# MindAttic project agent entrypoint

Shared workflow: read [`../MINDATTIC_AGENT.md`](../MINDATTIC_AGENT.md) and `../mindattic-agent-standard/AGENTS.md`.
This file adds project context only. Then read `README.md`, `DESIGN.md` (the conventions of record) and
`docs/RELEASE.md`.

Project context: Dissertation.Tools is the PowerShell toolkit both dissertations share
(Dissertation.SyntheticExchangeTheory, Dissertation.ElenchusAtScale). Any change must keep both exporting.

Check (no build step; Windows PowerShell 5.1):

```powershell
cd ..\Dissertation.SyntheticExchangeTheory
$env:DISSERTATION_TOOLS_DRYRUN = 1; powershell -File scripts\export.ps1; Remove-Item Env:DISSERTATION_TOOLS_DRYRUN
powershell -File ..\Dissertation.Tools\scripts\Measure-Words.ps1 -ProjectRoot .
```
