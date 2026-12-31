"""Refreshes a paper's public repo from its private one.
Usage: python public_copy.py <private repo folder>
The private repo's public-copy.json names what goes ("include", files or folders tracked by git), what of that stays behind ("exclude"),
the public repo's folder beside it ("to") and words that must not be in it ("never"). Nothing else is copied. If one of those words, an
email address or a path on somebody's computer is found, inside the Word, ePub and PDF files too, nothing is copied at all.
It doesn't commit. The public repo's own README.md, .gitignore and LICENSE are left as they are."""
import fnmatch, json, os, re, shutil, subprocess, sys, zipfile

root = os.path.abspath(sys.argv[1])
rules = json.load(open(os.path.join(root, "public-copy.json"), encoding="utf-8"))
to = os.path.join(os.path.dirname(root), rules["to"])
own = ("README.md", ".gitignore", "LICENSE")
if not os.path.isdir(os.path.join(to, ".git")): sys.exit("No git repo at " + to)

tracked = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8").split("\0")
def named(path, names): return any(path == n or path.startswith(n.rstrip("/") + "/") or fnmatch.fnmatch(path, n) for n in names)
going = [p for p in tracked if p and named(p, rules["include"]) and not named(p, rules.get("exclude", [])) and p not in own and os.path.exists(os.path.join(root, p))]

never = re.compile("|".join([r"[\w.+-]+@(?:mindattic|gmail|outlook|hotmail)\.\w+", r"[A-Z]:\\+(?:Users|Projects)", *rules.get("never", [])]), re.I)
def texts(path):
    data = open(path, "rb").read()
    if path.endswith((".docx", ".epub")):
        with zipfile.ZipFile(path) as z: return [z.read(n).decode("utf-8", "ignore") for n in z.namelist()]
    if path.endswith(".pdf"): return [data.decode("latin-1"), subprocess.run(["pdftotext", path, "-"], capture_output=True, check=True).stdout.decode("utf-8", "ignore")]
    return [data.decode("utf-8", "ignore")]
bad = [(p, sorted(set(m.group(0) for t in texts(os.path.join(root, p)) for m in never.finditer(t)))[:4]) for p in going]
bad = [b for b in bad if b[1]]
if bad: sys.exit("Nothing copied. Not for the public:\n" + "\n".join(f"  {p}: {w}" for p, w in bad))

there = subprocess.run(["git", "-C", to, "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8").split("\0")
for p in there:
    if p and p not in own and p not in going and os.path.exists(os.path.join(to, p)): os.remove(os.path.join(to, p)); print("gone:", p)
for p in going:
    os.makedirs(os.path.dirname(os.path.join(to, p)) or to, exist_ok=True)
    shutil.copyfile(os.path.join(root, p), os.path.join(to, p))
print(len(going), "files ->", to)
