"""Rebuild the web fonts in assets/fonts from the OpenType files in fonts/ (needs: pip install fonttools brotli).

Only wanted when a manuscript uses a character the web fonts lack; the results are committed.
"""
from pathlib import Path

from fontTools import subset

HERE = Path(__file__).resolve().parent
TEXT = "U+0020-024F,U+0250-02FF,U+0300-036F,U+0370-03FF,U+0400-045F,U+1E00-1EFF,U+2000-206F,U+2070-209F,U+20AC,U+2100-214F,U+2150-218F," \
       "U+2190-21FF,U+2200-22FF,U+2308-230B,U+25A0-25FF,U+2713,U+2717,U+27E8,U+27E9,U+FB00-FB06"
MATH = TEXT + ",U+2300-23FF,U+27C0-27FF,U+2900-29FF,U+2A00-2AFF,U+1D400-1D7FF"
JOBS = {"NewCM10-Book": "ncm-book", "NewCM10-BookItalic": "ncm-book-italic", "NewCM10-Bold": "ncm-bold", "NewCM10-BoldItalic": "ncm-bold-italic",
        "NewCMMono10-Book": "ncm-mono", "NewCMMath-Book": "ncm-math"}
for source, target in JOBS.items():
    out = HERE / "assets" / "fonts" / f"{target}.woff2"
    out.parent.mkdir(parents=True, exist_ok=True)
    args = [str(HERE / "fonts" / f"{source}.otf"), f"--output-file={out}", "--flavor=woff2", f"--unicodes={MATH if 'math' in target else TEXT}",
            "--layout-features=kern,liga,clig,calt,ccmp,locl,mark,mkmk,lnum,tnum,ssty,dtls,flac"]
    subset.main(args)
    print(target, out.stat().st_size // 1024, "KB")
