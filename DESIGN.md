# Dissertation.Tools: design

**Tickets:** SET-T53 (built inside `SyntheticExchangeTheory/academic/`), SET-T54 (lifted into this
standalone repo, `Dissertation.Tools`, which projects find beside their own repo as `..\Dissertation.Tools`).

## Problem

Synthetic Exchange Theory (SET) grew a working toolset for writing a verified academic manuscript:
an `export.json` plus `scripts/export.ps1` over MindAttic.Export, the `references/VERIFICATION.md`
and `references/UNRETRIEVED.md` ledgers, the `references/research-notes/` layout, a written
word-count rule, the GitHub Pages `docs.yml` caller, and a verification and correction ledger
appendix. The Gadfly dissertation, Elenchus at Scale (GAD-T256), was to be "structured like
Synthetic Exchange Theory". Copying SET's files by hand would fork every convention on day one.
This toolkit holds them once.

## Scope

In scope: the scripts and the template files; the conventions they encode, written down here.
Out of scope: rendering (MindAttic.Export owns it), this repo's brochure page (MindAttic.Agency
owns it; the papers' own sites are built by `paper-site/`, see `docs/paper-site.md`), figures (SET's `scripts/figures/` stays SET-specific), and any
manuscript text. Migrating SET changes no chapter, note, ledger or export.

## Layout

```
Dissertation.Tools/
  README.md                    what it is and how to use it
  DESIGN.md                    this file: the conventions of record
  scripts/
    Academic.Common.ps1        shared helpers (JSON with comments, git root, finding MindAttic.Export)
    Export-Manuscript.ps1      export a project through MindAttic.Export
    Publish-Exports.ps1        copy the newest bundle into exports/ and the Pages article
    Measure-Words.ps1          the word-count rule
    New-AcademicProject.ps1    scaffold a new manuscript from template/
  template/                    files a new manuscript starts from ({{TOKENS}} filled in)
    academic.json
    export.json
    scripts/export.ps1
    chapters/00-front-matter.md
    chapters/90-appendix-verification-ledger.md
    references/VERIFICATION.md
    references/UNRETRIEVED.md
    references/research-notes/README.md
    .github/workflows/docs.yml
```

## The project contract

A manuscript is a folder (the **project root**) holding `academic.json`, `export.json`, `chapters/`
and `references/`. It may be a whole repo (SET, Elenchus at Scale) or a subfolder of one (how the
Gadfly dissertation started, before GAD-T417 split it into its own repo so it would stop riding
along on the exam app's CI, deploys and Pages site). Every path in `academic.json` is relative to
the project root. The `.github/workflows/docs.yml` caller belongs to the git root, not the project
root.

### `academic.json`

```json
{
  "export": "export.json",
  "wordCount": {
    "chapters": "chapters",
    "body": [ "0[1-9]-*.md" ],
    "exclude": [ "*-references.md" ],
    "note": "free text printed with the count"
  },
  "publish": {
    "directory": "exports",
    "name": "Synthetic Exchange Theory",
    "formats": [ "pdf", "docx", "md" ],
    "pages": "docs/synthetic-exchange-theory.md"
  }
}
```

### `export.json`

Unchanged MindAttic.Export bundle definition (title page, `sources`, `outputDirectory`,
`fileBaseName`, `formats`, `profile`, `toc`, `math`, ...). Dissertation.Tools reads it only to find the output
folder and base name when publishing.

### `scripts/export.ps1` (the per-project shim)

The only script a project carries. It finds the toolkit, in order: `$env:DISSERTATION_TOOLS_HOME`; the
sibling repo `..\Dissertation.Tools` beside the project's git root; the legacy `$env:MINDATTIC_ACADEMIC`.
It passes its arguments to `Export-Manuscript.ps1`. Its command line is
`powershell -File scripts\export.ps1 [-Formats pdf,docx] [-Publish]`. With `DISSERTATION_TOOLS_DRYRUN` set
to any value it prints the toolkit folder it found and exits without exporting.

MindAttic.Export is found the same way: `$env:MINDATTIC_EXPORT`, else
`..\MindAttic.Export\MindAttic.Export.Cli` beside the git root.

## Conventions of record

### Writing standard (DT-T30)

The standard of record for every manuscript (owner, 2026-12-11). A manuscript that departs from it is
revised, not excused.

- **Pure academic register.** The text is about the subject, never about the tooling or the project
  that produced it: no ticket IDs, commit hashes, repo or script names, agent sessions or build
  history in the chapters. Where the method of writing must be disclosed, it is stated once, in the
  front matter's authorship statement, in general terms. A system studied as a case is described as a
  system, by what it does, not by how this workspace runs it. Identifiers a reader needs to reproduce
  a measurement (record IDs, commit hashes, file names) may appear only in a data-availability
  appendix, never in the argument.
- **Factual, not dry.** Plain, precise prose. Interest is allowed where the evidence earns it: a
  striking result may be stated as striking; nothing is made striking that the evidence does not show.
- **Evidence leads.** Evidence for and against a claim is given at equal weight; counter-evidence and
  failed predictions are reported, not footnoted away.
- **No conclusion without support.** Every conclusion rests on the cited research or on the
  manuscript's own reported results. A claim the evidence does not yet support is stated as a
  hypothesis, in those words, or cut.
- **Full APA 7 citations.** Every in-text citation of a specific claim carries a locator (page,
  section, table or figure). Every reference entry is complete APA 7. A DOI is given only once it has
  been confirmed to resolve to that work; an unconfirmed DOI is removed, not guessed. A source's
  verification level (below) is never raised by a rewrite.
- **Research at sibling scale.** A manuscript's literature, research notes and ledger reach the depth
  its sibling manuscripts reach; a thin section is researched, not padded.
- **Title.** The title is the repo's name (`Dissertation.ElenchusAtScale` is *Elenchus at Scale*);
  a memorable line belongs in the subtitle.

### Exports

- Chapters are `chapters/NN-slug.md`, read in file-name order; each starts with exactly one `#`
  heading (`# Chapter N: Title`, `# Appendix X: Title`, `# References`, or a front-matter
  section); every `#` heading starts a new page and a contents entry. The title page and contents
  come from `export.json`.
- Every export is a versioned bundle `<fileBaseName> V<N>.*` with `description.txt` and
  `keywords.txt`, written to `exports/bundles/` in the repo (`outputDirectory`), never to a folder
  outside it; each version is kept in `exports/bundles/Archives\v<N>\` (archive, never delete).
  Versions are whole numbers assigned by MindAttic.Export. `fileBaseName` is the repo's name in
  capitals (`ELENCHUS-AT-SCALE`) or its established initials (`SET`), never a promotional phrase.
- Never hand-edit an export. Edit the chapters, export, then publish: the newest `.pdf`, `.docx`
  and `.md` are copied into `exports/` under the work's title with no version suffix, and the
  `.md` also to the Pages article (`Publish-Exports.ps1`, or `export.ps1 -Publish`).

### Verification

- Citations are APA 7, inline. **Never present an unopened source as verified.**
- Three levels: **Full text read** (or the relevant parts, stated in brackets after the entry),
  **Abstract or publisher page read** (claims confined to what that page establishes), and
  **Record located** (bibliographic record only; cite for central, widely documented claims and
  flag for a library check). Books whose cited passages were found by searching the work's own
  text, with the rest unread, are listed separately under Full text read.
- Adding a citation: add the reference entry, add its level to the ledger appendix, add a
  research-note entry, and check in-text and reference-list forms match. Removing one: remove the
  reference entry if it is now orphaned.

### The ledger appendix

The manuscript's last appendix is the verification ledger (SET: Appendix C). Fixed sections:
`.1` Full text read, `.2` Abstract or publisher page read, `.3` Record located, `.4` Corrections
made to the working draft (numbered, cumulative, never renumbered), `.5` Checks closed. Each later
review or verification pass appends its own section (`.6`, `.7`, ...) saying what it checked, what
it changed and which items remain open. Open items live at the end of the newest pass that lists
them; `references/VERIFICATION.md` points to that section.

### `references/`

- `VERIFICATION.md`: a dated summary of verification status, the levels, the most significant
  corrections, and the items still to confirm before submission, pointing into the ledger appendix.
- `UNRETRIEVED.md`: the library list. Numbered sections by kind of gap (checked only at the cited
  passage; cited from a preprint because the published version could not be opened; removed for
  want of a copy), each a table of `Work | What was checked | Cited in | Copy to get`.
- `research-notes/README.md` indexes the notes and maps any working-draft chapter numbers onto the
  final ones. Notes are `NN-domain.md` (numbered by research pass, `00-` for the transcript
  digest) or `topic-slug.md` for a companion paper. Each source is a `### AuthorYear` entry with
  bullets: full reference, `Verification:` level and what was opened, `Content:` what it actually
  establishes, `Use:` how the manuscript uses it. Each file ends with "Corrections to the draft"
  and "Synthesis notes".

### Word counts

Whitespace-separated words in the committed chapter files, after removing LaTeX math
(`$$...$$`, `$...$`, `\[...\]`, `\(...\)`), fenced and inline code, HTML comments and processing
instructions, and link and image targets (link text is kept). **Body** is the files matching
`wordCount.body`; **total** is every chapter file except `wordCount.exclude` (the reference list).
A stated count gives both figures, says what each includes, and is dated ("Counted 5 November
2026"). `Measure-Words.ps1` prints them; it never writes them into the text.

### Pages

The git root carries the thin `docs.yml` caller of this repo's reusable `paper-pages.yml`, which
builds the paper's web edition from `chapters/` and publishes nothing else (`docs/paper-site.md`).

## Projects using it

- **Synthetic Exchange Theory** (`mindattic/SyntheticExchangeTheory`): a whole-repo project; its
  `academic.json` encodes the word-count rule (body `01`-`09`, references excluded) and the publish
  step. It was the source the template was cut from.
- **Elenchus at Scale** (`mindattic/ElenchusAtScale`): a whole-repo project, originally scaffolded
  with `New-AcademicProject.ps1` as a subfolder of `mindattic/Gadfly` (`dissertation/`) and split
  into its own repo by GAD-T417.

Both keep their own `export.json` output folders. Both carry the shim above and find this repo as
`..\Dissertation.Tools` beside their git root.

## Starting a new manuscript

```
cd D:\Projects\MyThesis
powershell -File ..\Dissertation.Tools\scripts\New-AcademicProject.ps1 `
  -Path dissertation -Title "My Thesis" -FileBaseName THESIS -Author "A. Author"
```

`-Author` is required. The scaffold never overwrites an existing file. The template's `export.json`
writes bundles to a relative `exports` folder under the project root (MindAttic.Export resolves a
relative `outputDirectory` against the folder holding `export.json`); point it elsewhere to keep
versioned bundles and their archive out of the repo.
