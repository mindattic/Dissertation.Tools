# The web edition of a paper

`paper-site/paper_site.py` turns a manuscript into a static site and `.github/workflows/paper-pages.yml` publishes it to
the paper repo's GitHub Pages. It reads `export.json`, `academic.json`, the chapters and git history. It never changes a
word of the manuscript.

## What a site holds

| Address | What it is |
|---|---|
| `/` | Article page: title, author, version, date, status, abstract, keywords, contents, citations, downloads |
| `/full-text.html` | The whole paper on one page, with a table of contents, linked citations and cross-references, and a print style |
| `/<slug>.pdf`, `.docx`, `.epub`, `.md` | Downloads, all made from the same chapters in the same run |
| `/<slug>.bib`, `/<slug>.ris`, `/CITATION.cff` | Citation files |

The pages carry Highwire (Google Scholar), Dublin Core and schema.org metadata. They load nothing from another site and
track nobody.

- **Date:** the last commit that touched a chapter.
- **Version:** the highest `V<N>` in `export.json`'s `outputDirectory`. If chapters were committed after that export, the
  site says "Version N, revised".
- **PDF:** typeset by Typst in New Computer Modern. It is not the PDF in `exports/`, which MindAttic.Export makes.
- **Links in the text:** "(Author, 2020)" links to its reference only when exactly one entry matches; "Section 3.5" links
  only when it can't mean another work's section. Anything doubtful stays plain text.
  A GitHub repo that answers 404 at build time (a private one) is named without a link.
- **A leading `# Title` heading** in the first chapter, with what stands under it, is left out: the title page carries it.

## Adopt it

One file. Copy `template/.github/workflows/docs.yml` over the paper repo's `.github/workflows/docs.yml`, then turn Pages
on once:

```powershell
cd D:\Projects\MindAttic\Dissertation.<Paper>
New-Item -ItemType Directory -Force .github\workflows | Out-Null
Copy-Item ..\Dissertation.Tools\template\.github\workflows\docs.yml .github\workflows\docs.yml
gh api -X POST repos/mindattic/Dissertation.<Paper>/pages -f build_type=workflow
git add .github/workflows/docs.yml
git commit -m "Paper published as a readable, downloadable web edition (<ticket>)"
git push
```

A new manuscript scaffolded by `New-AcademicProject.ps1` has the file already. If `academic.json` is in a subfolder, add
`with: { project: <folder> }` to the job. The manuscript needs a `# Abstract`, a `**Keywords:**` line in it, and a
`# References` section with one paragraph per entry.

A change in Dissertation.Tools does not rebuild the papers. Run `gh workflow run docs.yml` in each, or push to it.

### Private repos

The workflow works for them too, and their Pages site is public. The site holds only the text of the files in
`export.json`'s `sources` and the pictures those files show, which must be in `figures/`, `chapters/`, `assets/` or
`images/`; the build stops otherwise. It links to the repo only when the repo is public.

## Optional settings in `academic.json`

```json
{
  "doi": "the DOI, once one is registered",
  "site": {
    "rights": "All rights reserved.",
    "status": "Preprint",
    "review": "Working paper, not peer reviewed",
    "authorType": "organization",
    "publisher": "MindAttic",
    "url": "https://example.org/paper/"
  }
}
```

All are optional. `authorType` decides how citations write the name: a one-word author is an organization, any other a
person.

## Getting a DOI from Zenodo

A paper has no DOI until a registry issues one, and nothing here makes one up: the build refuses a placeholder. Zenodo
issues them free. Only the owner can do this, because it needs an account and publishing there can't be undone.

1. Decide the licence. Zenodo asks for one, and it applies to what is uploaded. The papers say "All rights reserved" now;
   if that changes, set `site.rights` to match.
2. Sign in at <https://zenodo.org> and choose **New upload**.
3. At "Do you already have a DOI for this upload?" choose **No**, then **Get a DOI now**. This reserves the DOI; it isn't
   registered until the record is published.
4. Put it in the paper's `academic.json` as `"doi": "10.5281/zenodo.…"`, commit and push. The site, the PDF's title page,
   the citations and the metadata then carry it.
5. Download the new PDF from the paper's site and upload that to the draft. Fill in the form from the site's citation
   section: type *Preprint*, the author exactly as the paper has it.
6. **Publish** soon after step 4: until then the DOI on the site doesn't resolve.

For a later version use **New version** on the Zenodo record; it gets its own DOI, and the record's "all versions" DOI
always leads to the newest.

The other route is Zenodo's GitHub integration, which archives a repo at each release. It can't reserve a DOI beforehand,
so the PDF can't carry it, and it archives the whole repo, not just the paper. If that is wanted anyway, it takes its
metadata from `.zenodo.json`, or from `CITATION.cff` when there is no `.zenodo.json`. This writes both into the repo:

```powershell
python D:\Projects\MindAttic\Dissertation.Tools\paper-site\paper_site.py --repo D:\Projects\MindAttic\Dissertation.<Paper> --citation-files
```

Use one route or the other, or the paper gets two records.

## Preview on this PC

Needs Python, and [Pandoc](https://github.com/jgm/pandoc/releases) and [Typst](https://github.com/typst/typst/releases) in
the versions the workflow names. If they aren't on `PATH`, name them:

```powershell
$env:PANDOC = 'D:\Tools\pandoc\pandoc.exe'; $env:TYPST = 'D:\Tools\typst\typst.exe'
python D:\Projects\MindAttic\Dissertation.Tools\paper-site\paper_site.py --repo D:\Projects\MindAttic\Dissertation.ElenchusAtScale --out D:\Temp\paper
python -m http.server 8000 --directory D:\Temp\paper
```

## Files

```text
paper-site/
  paper_site.py         the generator (standard library only)
  make_fonts.py         rebuilds assets/fonts from fonts/; needed only for a new character
  fonts/                New Computer Modern and Liberation Sans for the PDF, with their licences
  assets/               copied to every site: styles, script, web fonts; paper.typ is the PDF's layout
```
