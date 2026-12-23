#!/usr/bin/env python3
"""Map a project for paper writing: docs, code, results, figures and gaps.

  scan_repo.py PROJECT --out scan.md
"""
import argparse
import json
import os
import re
import sys

SKIP = {"node_modules", ".git", "venv", ".venv", "env", "__pycache__", "dist", "build", ".next", "target", ".idea",
        ".vscode", "site-packages", ".cache", ".ipynb_checkpoints", "ieee-paper-output", "vendor", ".tox", "coverage"}
SECRET = re.compile(r"(^\.env|secret|credential|password|\.pem$|\.key$|id_rsa|id_ed25519|\.p12$|token)", re.I)
CODE = {".py": "Python", ".ipynb": "Notebook", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
        ".jsx": "JavaScript", ".java": "Java", ".c": "C", ".cpp": "C++", ".cc": "C++", ".h": "C/C++", ".rs": "Rust",
        ".go": "Go", ".r": "R", ".m": "MATLAB", ".jl": "Julia", ".cs": "C#", ".swift": "Swift", ".kt": "Kotlin",
        ".php": "PHP", ".rb": "Ruby", ".scala": "Scala", ".sql": "SQL", ".sh": "Shell", ".dart": "Dart", ".v": "Verilog"}
DEPS = {"requirements.txt", "pyproject.toml", "package.json", "environment.yml", "Cargo.toml", "go.mod", "pom.xml",
        "build.gradle", "setup.py", "Gemfile", "Pipfile", "DESCRIPTION"}
METRIC = re.compile(r"accuracy|\bauc\b|\bf1\b|precision|recall|\brmse\b|\bmae\b|\bmse\b|\bloss\b|\br2\b|latency|"
                    r"throughput|\bbleu\b|\bmap\b|\biou\b|speedup|\bscore\b|p-value|\berror rate\b", re.I)
RESULT = re.compile(r"result|metric|eval|score|benchmark|\blog|report|output|experiment", re.I)


def read(p, n=200000):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read(n)
    except OSError:
        return ""


def nb_text(p):
    try:
        nb = json.loads(read(p, 50_000_000))
    except ValueError:
        return "", ""
    src, out = [], []
    for c in nb.get("cells", []):
        src.append("".join(c.get("source", [])))
        for o in c.get("outputs", []):
            t = o.get("text") or o.get("data", {}).get("text/plain") or []
            out.append("".join(t) if isinstance(t, list) else t)
    return "\n".join(src), "\n".join(out)


def size(n):
    return "%.1f MB" % (n / 1e6) if n > 1e6 else "%.0f KB" % max(1, n / 1e3)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--out")
    a = ap.parse_args()
    root = os.path.abspath(a.project)
    if not os.path.isdir(root):
        sys.exit("Not a folder: " + root)
    files, skipped = [], 0
    for d, ds, fs in os.walk(root):
        ds[:] = sorted(x for x in ds if x not in SKIP and not x.startswith("."))
        for f in sorted(fs):
            if SECRET.search(f):
                skipped += 1
                continue
            p = os.path.join(d, f)
            if f.startswith(".") or os.path.islink(p):
                continue
            files.append((os.path.relpath(p, root), os.path.getsize(p)))
    o = ["# Project scan: %s" % os.path.basename(root), "", "%d files%s." % (
        len(files), "; %d with secret-like names were skipped and not opened" % skipped if skipped else "")]

    subs = {}
    for f, _ in files:
        parts = f.split(os.sep)
        if len(parts) > 1 and (parts[1] in DEPS or (len(parts) == 2 and (
                parts[1].lower().startswith("readme") or os.path.splitext(f)[1] in (".py", ".ipynb")))):
            subs.setdefault(parts[0], []).append(parts[1])
    looks = {k: v for k, v in subs.items() if k not in ("src", "scripts", "tests", "test", "docs", "lib", "app", "notebooks",
                                                        "tools", "examples", "utils", "models", "data")}
    if len(looks) > 1:
        o += ["", "## Possibly several separate projects", "",
              "If the prompt does not say which one, ask the user together with the format question.", ""]
        o += ["- `%s/` (%s)" % (k, ", ".join(v[:4])) for k, v in looks.items()]

    langs, code = {}, []
    for f, s in files:
        e = os.path.splitext(f)[1].lower()
        if e in CODE and s < 5e6:
            t = nb_text(os.path.join(root, f))[0] if e == ".ipynb" else read(os.path.join(root, f), 2_000_000)
            n = sum(1 for l in t.splitlines() if l.strip())
            langs[CODE[e]] = langs.get(CODE[e], 0) + n
            code.append((n, f))
    o += ["", "## Code", "", ", ".join("%s %d lines" % x for x in sorted(langs.items(), key=lambda x: -x[1])) or "None found.", ""]
    code.sort(reverse=True)
    o += ["- `%s` (%d lines)" % (f, n) for n, f in code[:40]]
    if len(code) > 40:
        o.append("- and %d more" % (len(code) - 40))

    docs = [f for f, s in files if os.path.splitext(f)[1].lower() in (".md", ".rst", ".pdf", ".docx", ".tex")
            or os.path.basename(f).lower().startswith("readme")]
    o += ["", "## Documents", ""] + (["- `%s`" % f for f in docs[:40]] or ["No README or documents. Work from the code."])
    o += ["", "## Dependencies and settings", ""]
    dep = [f for f, _ in files if os.path.basename(f) in DEPS or re.search(r"config.*\.(ya?ml|json|toml)$", f, re.I)]
    o += ["- `%s`" % f for f in dep[:30]] or ["None found."]
    o += ["", "## Citation and author details", ""]
    cit = [f for f, _ in files if os.path.basename(f) in ("CITATION.cff", "AUTHORS", "AUTHORS.md", "LICENSE") or f.endswith(".bib")]
    o += ["- `%s`" % f for f in cit] or ["None found. Use author placeholders unless the prompt names authors."]

    o += ["", "## Possible results", "", "Lines that mention a metric and contain a number. Open the file before using any.", ""]
    n_res = 0
    for f, s in files:
        e = os.path.splitext(f)[1].lower()
        p = os.path.join(root, f)
        if e == ".ipynb":
            t = nb_text(p)[1]
        elif e in (".txt", ".log", ".json", ".md", ".rst", ".out", ".yaml", ".yml") or (e in (".csv", ".tsv") and s < 200000):
            if os.path.basename(f) in ("package-lock.json", "package.json", "tsconfig.json"):
                continue
            t = read(p)
        else:
            continue
        head = t.splitlines()
        hits = [(i + 1, l.strip()) for i, l in enumerate(head) if METRIC.search(l) and re.search(r"\d", l) and len(l) < 400]
        if not hits and e in (".csv", ".tsv") and head and METRIC.search(head[0]):
            hits = [(i + 1, l) for i, l in enumerate(head[:6])]
        if hits:
            n_res += 1
            o.append("- `%s`" % f)
            o += ["    - line %d: %s" % (i, l[:180]) for i, l in hits[-8:]]
    arrays = [(f, s) for f, s in files if os.path.splitext(f)[1].lower() in (".npy", ".npz", ".pkl", ".parquet", ".pt", ".h5", ".onnx", ".joblib", ".mat", ".xlsx")
              or (os.path.splitext(f)[1].lower() in (".csv", ".tsv") and (s >= 200000 or RESULT.search(f)))]
    if not n_res:
        o.append("No recorded metrics found in text files.")
    o += ["", "## Data, models and saved outputs", ""]
    o += ["- `%s` (%s)" % (f, size(s)) for f, s in arrays[:40]] or ["None found."]
    if arrays and not n_res:
        o += ["", "Saved predictions can often be scored against labels without retraining. That gives real, citable numbers."]
    imgs = [f for f, s in files if os.path.splitext(f)[1].lower() in (".png", ".jpg", ".jpeg", ".svg") and s > 5000]
    o += ["", "## Images", ""] + (["- `%s`" % f for f in imgs[:30]] or ["None found."])
    text = "\n".join(o) + "\n"
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("Wrote " + a.out)
    else:
        print(text)


if __name__ == "__main__":
    main()
