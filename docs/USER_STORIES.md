---
codex: 1
project: Dissertation.Tools
code: DT
layer: stories
status: living
updated: 2026-11-22
---
<!-- GENERATED from MindAttic.Tickets/data/Tickets.db by `tickets db render`. Do not edit: this file is rewritten from the database; change stories and tickets with the tickets CLI. -->

# Dissertation.Tools — User Stories
> ✅ done (shipped & tested) · 🟡 partial · ⬜ planned. Every ✅ cites the test.

## Priority backlog
_Nothing recorded yet._

## Tickets
> Permanent log of every change and fix — this repo's ticket system. Rows are append-only: never
> delete or reword one; only move its Status (open → closed / wont-do) and fill in Ref. Status is
> a word, not a glyph, so tickets don't count toward the story index. Keep this section last.

| ID | Date | Type | Status | Summary | Ref |
|---|---|---|---|---|---|
| DT-T1 | 2026-11-22 | docs | closed | Start the permanent ticket log in the ticket database | — |
| DT-T2 | 2026-11-22 | feature | open | Publish-Exports.ps1: finish, check and commit the Download line (PDF/Word linked to exports/ on GitHub) on the Pages copy of the manuscript; the code is already written, uncommitted, in scripts/Academic.Common.ps1 and scripts/Publish-Exports.ps1 | — |
| DT-T3 | 2026-11-24 | fix | wont-do | Hunt the whole repo for real bugs with no time limit and fix every confirmed one | portfolio reset: open-ended bughunt, out of scope |
| DT-T4 | 2026-11-27 | feature | open | The published Pages article links out to the downloadable PDF and Word copies | — |
| DT-T5 | 2026-11-27 | feature | open | Polish and release 1.0: the documentation describes the toolkit and its manuscripts as they are, and v1.0.0 is tagged | — |
| DT-T6 | 2026-11-27 | feature | open | The published article links to the downloadable PDF and Word copies | — |
| DT-T7 | 2026-11-27 | feature | open | The documentation names the current repos, Pages URLs, ledger appendix letters and word-count rules | — |
| DT-T8 | 2026-11-27 | feature | open | A CHANGELOG and a v1.0.0 tag on main | — |
| DT-T9 | 2026-11-27 | docs | open | docs/overview.md and DESIGN.md: replace mindattic/SyntheticExchangeTheory and mindattic/ElenchusAtScale with the Dissertation.* repo names and Pages URLs, SET ledger Appendix C with D, SET body 01-09 with 01-10, and document the Download line | — |
| DT-T10 | 2026-11-27 | chore | open | Write CHANGELOG.md (Provenance lift, rename, env var rename, Download line) and tag v1.0.0 on main; push the tag | — |
| DT-T11 | 2026-11-27 | feature | wont-do | MS-54 check #1 (exists) fails: CHANGELOG and v1.0.0 tag on main | portfolio reset: covered by the milestone's own tasks; the check passes when they are done (steward does not re-propose a declined check ticket) |
| DT-T12 | 2026-11-29 | feature | closed | Replace the README-rendered GitHub Page with a marketing brochure (.github/brochure.json, shared Agency generator, MAT-T356) | f7d7ea6 |
| DT-T13 | 2026-11-29 | chore | closed | README.md becomes the standard short pointer to the repo's MindAttic docs wiki page; its full content moves to docs/overview.md, the wiki front page (MAT-T355) | — |
| DT-T14 | 2026-11-30 | feature | closed | Scaffold, export, publish, count and verify: the shared toolkit both dissertations use from ..\Dissertation.Tools | built: 07b922a, 96a1365, 4e986fe |
| DT-T15 | 2026-11-30 | feature | closed | The PowerShell scripts a manuscript calls through its scripts\export.ps1 shim | built: scripts/ |
| DT-T16 | 2026-11-30 | feature | closed | New-AcademicProject.ps1 starts a new manuscript from template/ with academic.json, export.json, the shim, the ledger appendix and references/ | built: scripts/New-AcademicProject.ps1, template/ |
| DT-T17 | 2026-11-30 | feature | closed | Export-Manuscript.ps1 exports PDF, Word and Markdown through MindAttic.Export as configured by export.json | built: scripts/Export-Manuscript.ps1 |
| DT-T18 | 2026-11-30 | feature | closed | Publish-Exports.ps1 copies the newest bundle into exports\ and the Pages article | built: scripts/Publish-Exports.ps1 |
| DT-T19 | 2026-11-30 | feature | closed | Measure-Words.ps1 counts body and total words by the rule in DESIGN.md | built: scripts/Measure-Words.ps1 |
| DT-T20 | 2026-11-30 | feature | closed | The template carries the verification ledger appendix, VERIFICATION.md, UNRETRIEVED.md and the research-notes layout | built: template/chapters/90-appendix-verification-ledger.md, template/references/ |
| DT-T21 | 2026-11-30 | feature | closed | The toolkit is its own repo with a brochure page and wiki docs | built: 07b922a, DT-T12, DT-T13 |
| DT-T22 | 2026-11-30 | feature | closed | The toolkit was lifted out of SET as Provenance and renamed Dissertation.Tools, env vars included | built: 07b922a, 96a1365, 4e986fe |
| DT-T23 | 2026-11-30 | chore | open | Move every Dissertation.* repo into one Dissertations repo with full history, one subfolder each, Tools at Tools/; archive the old GitHub repos and move the old local folders aside | — |
| DT-T24 | 2026-11-30 | chore | open | git subtree add ElenchusAtScale, SyntheticExchangeTheory, NestedHierarchyAbstraction and Tools into D:\Projects\MindAttic\Dissertations; fix Tools' sibling paths and workspace docs; push mindattic/Dissertations; archive old repos after owner OK | — |
| DT-T25 | 2026-12-03 | chore | closed | Commit the uncommitted Publish-Exports downloads line (links to the other exported formats on the Pages copy) and its Get-AcademicGitHubRawBase helper (MAT-T541) | aa687f4 |
| DT-T26 | 2026-12-03 | chore | open | Where a non-epic ticket filed without a parent is seated and flagged, so none enters the plan unseated; move its children to where they really belong | — |
| DT-T27 | 2026-12-03 | chore | closed | Where a non-epic ticket filed without a parent is seated and flagged, so none enters the plan unseated; move its children to where they really belong | children done |
| DT-T28 | 2026-12-03 | chore | closed | Commit the uncommitted export.ps1 change in the Dissertations repo (not in the ticket database; DT tickets cover it since DT-T24): find the toolkit in Tools at the repo root first (MAT-T541) | 57283e8 |
| DT-T29 | 2026-12-03 | chore | closed | Where a non-epic ticket filed without a parent is seated and flagged, so none enters the plan unseated; move its children to where they really belong | children done |
| DT-T30 | 2026-12-11 | docs | closed | Writing standard of record for every manuscript: pure academic register, factual not dry, evidence leads and no conclusion without support, full APA 7 citations, sibling-scale research; exports into the repo (exports/bundles), never ePub (owner 2026-12-11) | staged |
| DT-T31 | 2026-12-11 | chore | open | Where a non-epic ticket filed without a parent is seated and flagged, so none enters the plan unseated; move its children to where they really belong | — |
| DT-T32 | 2026-12-11 | chore | open | Nightly growth (owner 2026-12-11): a scheduled 03:00 session researches the shared Dissertation.Tools SCRATCHPAD leads, adds verified findings, and grows this manuscript under the DT-T30 writing standard, re-exporting with -Publish so older versions stay in exports/bundles/Archives; standing ticket for those commits | — |
| DT-T33 | 2026-12-11 | docs | wont-do | Export V3 after the first writing-standard pass and the proceedings-link fixes | Filed in Dissertation.Tools by mistake; refiled as SET-T121 in Dissertation.SyntheticExchangeTheory |
| DT-T34 | 2026-12-20 | feature | closed | Publish-Exports.ps1 replaces the paper's PDF on www.mindattic.com/dissertations/ (old deleted, new uploaded and size-checked, -NoWeb skips; publish.webName/webReplaces) through new scripts/publish-web.js (owner request 2026-12-11) | a3b2cf9 |
