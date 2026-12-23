#!/usr/bin/env python3
"""Build an IEEE paper.  build.py paper.md --refs refs.json --format docx|pdf|latex --out DIR"""
import argparse
import base64
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from html import escape

import mathconv
from paperlib import Paper, PaperError, ieee_ref, image_size, inline, minus, smart

COL, FULL = 3.5, 7.25  # inches


def authors_of(p):
    if p.meta.get("anonymous"):
        return [{"name": "Anonymous Authors"}]
    return p.meta.get("authors") or [{"name": "[[TODO: author name]]", "affiliation": "[[TODO: affiliation]]"}]


def author_lines(a):
    return [(k, a[k]) for k in ("affiliation", "organization", "location", "email") if a.get(k)]


def img_path(p, src):
    f = os.path.normpath(os.path.join(p.dir, src))
    if not os.path.exists(f):
        raise PaperError("Figure file not found: %s" % f)
    return f


# ---------------------------------------------------------------- HTML / PDF
def h_inline(p, text):
    def go(toks):
        o = ""
        for t in toks:
            if t[0] == "text":
                o += escape(smart(t[1]), False)
            elif t[0] in ("b", "i"):
                o += "<%s>%s</%s>" % (t[0], go(t[1]), t[0])
            elif t[0] == "code":
                o += "<code>%s</code>" % escape(t[1], False)
            elif t[0] == "math":
                o += mathconv.to_mathml(t[1])
            elif t[0] == "cite":
                o += escape(p.cite_text(t[1]))
            elif t[0] == "ref":
                o += p.label(t[1], t[2]).replace(" ", "&nbsp;")
            elif t[0] == "todo":
                o += "<mark>[%s]</mark>" % escape(t[1])
            elif t[0] == "link":
                o += '<a href="%s">%s</a>' % (escape(t[2]), escape(t[1]))
        return o
    return go(inline(text))


CSS = """
@page { size: 8.5in 11in; margin: 0.75in 0.625in 1in 0.625in; }
* { box-sizing: border-box; }
body { margin: 0; font: 10pt/11.6pt "Times New Roman", "Liberation Serif", "Nimbus Roman", Times, serif; color: #000; }
h1 { font-size: 24pt; line-height: 27pt; font-weight: normal; text-align: center; margin: 0 0 12pt; }
.authors { display: flex; flex-wrap: wrap; justify-content: center; gap: 8pt 18pt; margin-bottom: 18pt; text-align: center; }
.authors .n { font-size: 11pt; } .authors .a { font-style: italic; } .authors > div { min-width: 1.9in; max-width: 3.4in; }
.body { columns: 2; column-gap: 0.25in; text-align: justify; hyphens: auto; }
p { margin: 0; text-indent: 0.14in; orphans: 2; widows: 2; }
.abs { font-weight: bold; font-size: 9pt; line-height: 10.4pt; margin-bottom: 5pt; }
h2 { font-size: 10pt; font-weight: normal; font-variant: small-caps; text-align: center; margin: 9pt 0 4pt; break-after: avoid; hyphens: manual; }
h3 { font-size: 10pt; font-weight: normal; font-style: italic; text-align: left; margin: 6pt 0 3pt; break-after: avoid; }
h4 { font-size: 10pt; font-weight: normal; font-style: italic; margin: 4pt 0 2pt 0.14in; break-after: avoid; }
ul, ol { margin: 3pt 0; padding-left: 0.25in; }
.eq { display: flex; flex-wrap: wrap; align-items: center; margin: 5pt 0; break-inside: avoid; }
.eq .l { flex: 1 1 0; } .eq math { flex: 0 0 auto; } .eq .n { flex: 1 0 2em; text-align: right; }
math { font-family: "STIX Two Math", "Cambria Math", "Latin Modern Math", "STIXGeneral", "Times New Roman", math; }
figure { margin: 8pt 0; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
figcaption { font-size: 8pt; line-height: 9.4pt; text-align: justify; margin-top: 4pt; }
.tab figcaption { text-align: center; margin: 0 0 4pt; } .tab .sc { font-variant: small-caps; }
.wide { column-span: all; }
table { border-collapse: collapse; margin: 0 auto; font-size: 8pt; line-height: 9.6pt; border-top: 0.8pt solid; border-bottom: 0.8pt solid; hyphens: manual; max-width: 100%; }
th { font-weight: bold; border-bottom: 0.5pt solid; } td, th { padding: 1.6pt 4pt; text-align: left; vertical-align: top; }
td.num, th.num { text-align: right; }
pre { font: 7.5pt/9pt "Courier New", monospace; white-space: pre-wrap; text-align: left; margin: 5pt 0; border-top: .5pt solid; border-bottom: .5pt solid; padding: 3pt 0; }
code { font: 8.5pt "Courier New", monospace; } a { color: inherit; text-decoration: none; }
.ref { text-align: left; font-size: 8pt; line-height: 9.4pt; padding-left: 0.25in; text-indent: -0.25in; margin-bottom: 1.5pt; overflow-wrap: anywhere; }
.ref span { display: inline-block; width: 0.25in; text-indent: 0; }
mark { background: #ffe66b; }
"""


def is_num(c):
    return bool(re.match(r"^[\s$*−+\-–±≤≥<>~]*\d[\d.,%\s$*×±−\-–\\pm]*(?:s|ms|x|MB|GB|KB)?$", c)) or c.strip() in ("", "-", "–", "—")


def num_cols(x):
    return [bool(x["rows"]) and j > 0 and all(is_num(r[j]) for r in x["rows"]) for j in range(len(x["head"]))]


def to_html(p):
    I = lambda t: h_inline(p, t)
    o = ['<!doctype html><html lang="en"><meta charset="utf-8"><title>%s</title><style>%s</style><body>' % (
        escape(p.meta.get("title", "")), CSS), "<h1>%s</h1><div class=authors>" % I(p.meta.get("title", ""))]
    for a in authors_of(p):
        o.append("<div><div class=n>%s</div>%s</div>" % (I(a["name"]), "".join(
            "<div%s>%s</div>" % (" class=a" if k in ("affiliation", "organization") else "", I(v)) for k, v in author_lines(a))))
    o.append('</div><div class=body><p class=abs><i>Abstract</i>—%s</p>' % I(p.abstract))
    if p.meta.get("keywords"):
        o.append("<p class=abs><i>Index Terms</i>—%s.</p>" % I(", ".join(p.meta["keywords"])))
    for x in p.blocks:
        t = x["t"]
        if t == "h":
            n = x["num"]
            pre = {1: n + ". ", 2: n + ". ", 3: n + ") "}[min(3, x["level"])] if n else ""
            o.append("<h%d>%s%s</h%d>" % (min(x["level"], 3) + 1, pre, I(x["text"]), min(x["level"], 3) + 1))
        elif t == "p":
            o.append("<p>%s</p>" % I(x["text"]))
        elif t == "list":
            g = "ol" if x["ordered"] else "ul"
            o.append("<%s>%s</%s>" % (g, "".join("<li>%s</li>" % I(i) for i in x["items"]), g))
        elif t == "eq":
            o.append("<div class=eq><span class=l></span>%s<span class=n>(%s)</span></div>" % (mathconv.to_mathml(x["tex"], True), x["num"]))
        elif t == "code":
            o.append("<pre>%s</pre>" % escape(x["text"]))
        elif t == "fig":
            f = img_path(p, x["src"])
            w, _ = image_size(f)
            width = min(FULL if x["wide"] else COL, w / 300.0 if w >= 600 else COL)
            with open(f, "rb") as fh:
                data = base64.b64encode(fh.read()).decode()
            o.append('<figure class="%s"><img style="width:%.2fin" src="data:image/%s;base64,%s"><figcaption>Fig. %s. %s</figcaption></figure>' % (
                "wide" if x["wide"] else "", width, "png" if f.lower().endswith("png") else "jpeg", data, x["num"], I(x["caption"])))
        elif t == "tab":
            nc = num_cols(x)
            c = lambda j: " class=num" if nc[j] else ""
            o.append('<figure class="tab %s"><figcaption>TABLE %s<br><span class=sc>%s</span></figcaption><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></figure>' % (
                "wide" if x["wide"] else "", x["num"], I(x["caption"]),
                "".join("<th%s>%s</th>" % (c(j), I(h)) for j, h in enumerate(x["head"])),
                "".join("<tr>%s</tr>" % "".join("<td%s>%s</td>" % (c(j), I(v)) for j, v in enumerate(r)) for r in x["rows"])))
    refs = p.ref_list()
    if refs:
        o.append("<h2>References</h2>")
        for n, r in enumerate(refs, 1):
            o.append("<div class=ref><span>[%d]</span>%s</div>" % (n, "".join(
                ("<i>%s</i>" if it else "%s") % escape(s, False) for s, it in ieee_ref(r))))
    return "\n".join(o) + "</div></body></html>"


def find_browser():
    c = [os.environ.get("CHROME_PATH", "")]
    for app, exe in (("Google Chrome",) * 2, ("Chromium",) * 2, ("Microsoft Edge",) * 2, ("Brave Browser",) * 2):
        c.append("/Applications/%s.app/Contents/MacOS/%s" % (app, exe))
    c += [shutil.which(n) or "" for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge")]
    for b in (os.environ.get(v, "") for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")):
        if b:
            c += [os.path.join(b, "Google", "Chrome", "Application", "chrome.exe"), os.path.join(b, "Microsoft", "Edge", "Application", "msedge.exe")]
    c += sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    return next((x for x in c if x and os.path.exists(x)), None)


def pdf_browser(p, out):
    b = find_browser()
    if not b:
        return False
    with tempfile.TemporaryDirectory() as d:
        src, tmp = os.path.join(d, "p.html"), os.path.join(d, "p.pdf")
        with open(src, "w", encoding="utf-8") as f:
            f.write(to_html(p))
        cmd = [b, "--headless=new", "--disable-gpu", "--no-first-run", "--user-data-dir=" + os.path.join(d, "prof"),
               "--no-pdf-header-footer", "--print-to-pdf=" + tmp, "file://" + src]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            proc.wait(timeout=90)
        except subprocess.TimeoutExpired:  # some versions print and then hang
            proc.kill()
            proc.wait()
        if not os.path.exists(tmp) or os.path.getsize(tmp) < 1000:
            return False
        shutil.copy(tmp, out)
    return True


# ---------------------------------------------------------------- LaTeX
TEX = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
       "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "–": "--", "—": "---", "“": "``", "”": "''", "‘": "`",
       "’": "'", "…": r"\ldots{}", "\u00a0": "~", "\u2009": r"\,", "×": r"$\times$", "±": r"$\pm$", "≤": r"$\leq$",
       "≥": r"$\geq$", "≈": r"$\approx$", "→": r"$\rightarrow$", "−": r"$-$", "°": r"$^\circ$", "µ": r"$\mu$",
       "≠": r"$\neq$", "<": r"$<$", ">": r"$>$", "|": r"$|$", "·": r"$\cdot$"}
TEX.update({v: "$\\%s$" % k for k, v in mathconv.GREEK.items() if k not in ("omicron",)})


def tx(s):
    s = minus(s)
    s = re.sub(r'"([^"]*)"', r"“\1”", s)
    return "".join(TEX.get(c, c) for c in s)


def t_inline(p, text):
    def go(toks):
        o = ""
        for t in toks:
            if t[0] == "text":
                o += tx(t[1])
            elif t[0] == "b":
                o += r"\textbf{%s}" % go(t[1])
            elif t[0] == "i":
                o += r"\emph{%s}" % go(t[1])
            elif t[0] == "code":
                o += r"\texttt{%s}" % tx(t[1])
            elif t[0] == "math":
                mathconv.parse(t[1])
                o += "$%s$" % t[1]
            elif t[0] == "cite":
                o += r"\cite{%s}" % ",".join(t[1])
            elif t[0] == "ref":
                p.label(t[1], t[2])
                r = r"\ref{%s:%s}" % (t[1], t[2])
                o += {"fig": "Fig.~" + r, "tab": "Table~" + r, "sec": "Section~" + r, "eq": r"\eqref{%s:%s}" % (t[1], t[2])}[t[1]]
            elif t[0] == "todo":
                o += r"\colorbox{yellow}{[%s]}" % tx(t[1])
            elif t[0] == "link":
                o += r"\href{%s}{%s}" % (t[2].replace("%", r"\%").replace("#", r"\#"), tx(t[1]))
        return o
    return go(inline(text))


ACC = {"\u0301": "'", "\u0300": "`", "\u0302": "^", "\u0308": '"', "\u0303": "~", "\u0304": "=", "\u0307": ".",
       "\u030c": "v", "\u0306": "u", "\u030b": "H", "\u0327": "c", "\u0328": "k", "\u030a": "r", "\u0323": "d"}
LETTERS = {"ß": r"\ss", "ø": r"\o", "Ø": r"\O", "æ": r"\ae", "Æ": r"\AE", "œ": r"\oe", "ł": r"\l", "Ł": r"\L", "ı": r"\i"}


def bib_tex(s):
    """BibTeX cuts first names to one byte, so accents must be written as {\\'E}."""
    o = ""
    for c in s:
        d = unicodedata.normalize("NFD", c)
        if c in LETTERS:
            o += "{%s}" % LETTERS[c]
        elif len(d) == 2 and d[1] in ACC:
            o += "{\\%s{%s}}" % (ACC[d[1]], d[0])
        elif c in "–—“”‘’…":
            o += TEX[c]
        else:
            o += c
    return o


def bibtex(p):
    out = []
    for k in p.cites:
        r = p.refs[k]
        t = r.get("type", "article")
        kind = {"article": "article", "conference": "inproceedings", "book": "book"}.get(t, "misc")
        b = lambda s: re.sub(r"(?<![\\])([&%#_$])", r"\\\1", str(s))
        names = lambda v: bib_tex(b(v))
        f = [("author", " and ".join("%s, %s" % (a["family"], a["given"]) if a.get("given") else "{%s}" % a["family"] for a in r.get("authors", []))),
             ("title", "{%s}" % r.get("title", ""))]
        if t == "conference":
            f.append(("booktitle", r.get("venue", "")))
        elif t == "article":
            f.append(("journal", r.get("venue", "")))
        elif t == "preprint" and r.get("arxiv"):
            f.append(("howpublished", "arXiv preprint arXiv:" + r["arxiv"]))
        elif t != "book":
            f.append(("howpublished", r.get("venue", "")))
        if t == "book":
            f.append(("publisher", r.get("publisher", "")))
        f += [("volume", r.get("volume", "")), ("number", r.get("issue", "")), ("pages", r.get("pages", "").replace("-", "--").replace("----", "--")),
              ("year", r.get("year", ""))]
        f.append(("note", "doi: " + r["doi"] if r.get("doi") else "Accessed: " + r["accessed"] if r.get("accessed") else ""))
        if r.get("url") and not r.get("doi"):
            f.append(("url", r["url"]))
        out.append("@%s{%s,\n%s\n}" % (kind, k, ",\n".join("  %s = {%s}" % (n, v if n == "url" else names(v)) for n, v in f if v)))
    return "\n\n".join(out) + "\n"


def write_latex(p, d):
    I = lambda t: t_inline(p, t)
    p.ref_list()
    os.makedirs(os.path.join(d, "figs"), exist_ok=True)
    cls = "journal" if p.meta.get("document_class") == "journal" else "conference"
    o = [r"\documentclass[%s]{IEEEtran}" % cls, r"\usepackage{iftex}", r"\ifPDFTeX\usepackage[utf8]{inputenc}\usepackage[T1]{fontenc}\else",
         r"% XeTeX and LuaTeX (Tectonic) lose IEEEtran's Times fonts unless they are named here",
         r"\usepackage{fontspec}",
         r"\setmainfont{texgyretermes}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]",
         r"\setmonofont{texgyrecursor}[Extension=.otf,UprightFont=*-regular,BoldFont=*-bold,ItalicFont=*-italic,BoldItalicFont=*-bolditalic]",
         r"\fi",
         r"\usepackage{cite,amsmath,amssymb,graphicx,booktabs,xcolor,textcomp,array}", r"\usepackage[hidelinks]{hyperref}", r"\begin{document}",
         r"\title{%s}" % I(p.meta.get("title", ""))]
    au = authors_of(p)
    if cls == "journal":
        o.append(r"\author{%s%%" % ", ".join(I(a["name"]) for a in au))
        o += [r"\thanks{%s: %s.}%%" % (I(a["name"]), ", ".join(I(v) for _, v in author_lines(a))) for a in au if author_lines(a)] + ["}"]
    else:
        o.append(r"\author{%s}" % "\n\\and\n".join(r"\IEEEauthorblockN{%s}%s" % (I(a["name"]), "\n\\IEEEauthorblockA{%s}" % r"\\ ".join(
            (r"\textit{%s}" if k in ("affiliation", "organization") else "%s") % I(v) for k, v in author_lines(a)) if author_lines(a) else "") for a in au))
    o += [r"\maketitle", r"\begin{abstract}", I(p.abstract), r"\end{abstract}"]
    if p.meta.get("keywords"):
        o += [r"\begin{IEEEkeywords}", I(", ".join(p.meta["keywords"])), r"\end{IEEEkeywords}"]
    n = 0
    for x in p.blocks:
        t = x["t"]
        lab = r"\label{%s}" % x["label"] if x.get("label") else ""
        if t == "h":
            c = ("section", "subsection", "subsubsection")[min(3, x["level"]) - 1]
            o.append("\n\\%s%s{%s}%s" % (c, "" if x["num"] else "*", I(x["text"]), lab))
        elif t == "p":
            o.append(I(x["text"]) + "\n")
        elif t == "list":
            e = "enumerate" if x["ordered"] else "itemize"
            o.append("\\begin{%s}\n%s\n\\end{%s}" % (e, "\n".join(r"\item " + I(i) for i in x["items"]), e))
        elif t == "eq":
            mathconv.parse(x["tex"])
            o.append("\\begin{equation}%s\n%s\n\\end{equation}" % (lab, x["tex"]))
        elif t == "code":
            o.append("{\\footnotesize\\begin{verbatim}\n%s\n\\end{verbatim}}" % x["text"])
        elif t == "fig":
            n += 1
            f = img_path(p, x["src"])
            pw = image_size(f)[0]
            wi = min(7.16 if x["wide"] else COL, pw / 300.0 if pw >= 600 else COL)
            if os.path.exists(os.path.splitext(f)[0] + ".pdf"):
                f = os.path.splitext(f)[0] + ".pdf"
            name = "fig%d%s" % (n, os.path.splitext(f)[1].lower())
            shutil.copy(f, os.path.join(d, "figs", name))
            s = "*" if x["wide"] else ""
            o.append("\\begin{figure%s}[t]\n\\centering\n\\includegraphics[width=%s]{figs/%s}\n\\caption{%s}%s\n\\end{figure%s}" % (
                s, "%.2fin" % wi if wi < COL or x["wide"] else r"\columnwidth", name, I(x["caption"]), lab, s))
        elif t == "tab":
            s = "*" if x["wide"] else ""
            spec = "".join("r" if q else "l" for q in num_cols(x))
            row = lambda r: " & ".join(I(c) for c in r) + r" \\"
            tab = "\\begin{tabular}{%s}\n\\toprule\n%s\n\\midrule\n%s\n\\bottomrule\n\\end{tabular}" % (
                spec, " & ".join(r"\textbf{%s}" % I(c) for c in x["head"]) + r" \\", "\n".join(row(r) for r in x["rows"]))
            o.append("\\begin{table%s}[t]\n\\centering\n\\caption{%s}%s\n\\footnotesize\n\\setlength{\\tabcolsep}{4pt}\n"
                     "\\sbox0{%s}%%\n\\ifdim\\wd0>\\linewidth\\resizebox{\\linewidth}{!}{\\usebox0}\\else\\usebox0\\fi\n\\end{table%s}" % (
                         s, I(x["caption"]), lab, tab, s))
    if p.cites:
        o += [r"\bibliographystyle{IEEEtran}", r"\bibliography{references}"]
        with open(os.path.join(d, "references.bib"), "w", encoding="utf-8") as f:
            f.write(bibtex(p))
    o.append(r"\end{document}")
    with open(os.path.join(d, "paper.tex"), "w", encoding="utf-8") as f:
        f.write("\n".join(o) + "\n")


def pdf_latex(p, out):
    """True when built, False when no engine is installed; raises on a compile error."""
    tec, mk, pl = shutil.which("tectonic"), shutil.which("latexmk"), shutil.which("pdflatex")
    if not (tec or mk or pl):
        return False
    with tempfile.TemporaryDirectory() as d:
        write_latex(p, d)
        base = [pl, "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "paper.tex"]
        if tec:
            cmds = [[tec, "--untrusted", "paper.tex"]]
        elif mk:
            cmds = [[mk, "-pdf", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "paper.tex"]]
        else:
            cmds = [base] + ([["bibtex", "paper"]] if p.cites else []) + [base, base]
        for c in cmds:
            r = subprocess.run(c, cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=600)
            if r.returncode:
                raise PaperError("LaTeX failed:\n" + r.stdout.decode("utf-8", "replace")[-2500:])
        shutil.copy(os.path.join(d, "paper.pdf"), out)
    return True


# ---------------------------------------------------------------- Word
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def run(text, **k):
    pr = ""
    if k.get("code"):
        pr += '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
    for a, tag in (("b", "<w:b/>"), ("i", "<w:i/>"), ("sc", "<w:smallCaps/>")):
        if k.get(a):
            pr += tag
    if k.get("code"):
        pr += '<w:sz w:val="17"/>'
    if k.get("hl"):
        pr += '<w:highlight w:val="yellow"/>'
    text = re.sub("[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % ("<w:rPr>%s</w:rPr>" % pr if pr else "", escape(text, False))


def d_inline(p, text, **k):
    def go(toks, k):
        o = ""
        for t in toks:
            if t[0] == "text":
                o += run(smart(t[1]), **k)
            elif t[0] in "bi":
                o += go(t[1], dict(k, **{t[0]: not k.get(t[0])}))
            elif t[0] == "code":
                o += run(t[1], **dict(k, code=1))
            elif t[0] == "math":
                o += mathconv.to_omml(t[1])
            elif t[0] == "cite":
                o += run(p.cite_text(t[1]), **k)
            elif t[0] == "ref":
                o += run(p.label(t[1], t[2]).replace(" ", "\u00a0"), **k)
            elif t[0] == "todo":
                o += run("[%s]" % t[1], **dict(k, hl=1))
            elif t[0] == "link":
                o += run(t[1], **k)
        return o
    return go(inline(text), k)


def para(style, content, extra=""):
    return '<w:p><w:pPr><w:pStyle w:val="%s"/>%s</w:pPr>%s</w:p>' % (style, extra, content)


def sect(cols):
    return ('<w:sectPr><w:type w:val="continuous"/><w:pgSz w:w="12240" w:h="15840"/><w:pgMar w:top="1080" w:right="900" w:bottom="1440" '
            'w:left="900" w:header="720" w:footer="720" w:gutter="0"/><w:cols w:num="%d" w:space="360"/></w:sectPr>' % cols)


def brk(cols):
    return '<w:p><w:pPr><w:pStyle w:val="Gap"/>%s</w:pPr></w:p>' % sect(cols)


def styles():
    def st(i, name, ppr="", rpr="", base="Normal"):
        return ('<w:style w:type="paragraph" w:styleId="%s"%s><w:name w:val="%s"/>%s<w:qFormat/><w:pPr>%s</w:pPr><w:rPr>%s</w:rPr></w:style>' % (
            i, "" if i[:7] in ("Heading", "Title", "Caption") else ' w:customStyle="1"', name, '<w:basedOn w:val="%s"/>' % base, ppr, rpr))
    sz = lambda n: '<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (n, n)
    sp = lambda b, a: '<w:spacing w:before="%d" w:after="%d"/>' % (b, a)
    c, j = '<w:jc w:val="center"/>', '<w:jc w:val="both"/>'
    kn = "<w:keepNext/>"
    return XML + '<w:styles %s><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>%s<w:lang w:val="en-US"/></w:rPr></w:rPrDefault></w:docDefaults>' % (NS, sz(20)) + \
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>' + "".join([
            st("Title", "Title", sp(0, 200) + c, sz(48)), st("Author", "Author", c, sz(22)), st("Affiliation", "Affiliation", c, sz(20)),
            st("Abstract", "Abstract", sp(0, 100) + '<w:ind w:firstLine="200"/>' + j, "<w:b/>" + sz(18)),
            st("BodyText1", "IEEE Body", '<w:spacing w:line="232" w:lineRule="exact"/><w:ind w:firstLine="200"/>' + j).replace('w:lineRule="exact"', 'w:lineRule="atLeast"'),
            st("ListItem", "IEEE List", '<w:ind w:left="360" w:hanging="200"/>' + j),
            st("Heading1", "heading 1", kn + sp(180, 80) + c + '<w:outlineLvl w:val="0"/>', "<w:smallCaps/>"),
            st("Heading2", "heading 2", kn + sp(120, 60) + '<w:outlineLvl w:val="1"/>', "<w:i/>"),
            st("Heading3", "heading 3", kn + sp(80, 40) + '<w:ind w:firstLine="200"/><w:outlineLvl w:val="2"/>', "<w:i/>"),
            st("Equation", "Equation", '<w:tabs><w:tab w:val="center" w:pos="2520"/><w:tab w:val="right" w:pos="5040"/></w:tabs>' + sp(100, 100)),
            st("Figure", "Figure", kn + sp(120, 40) + c), st("Caption", "caption", sp(0, 140) + j, sz(16)),
            st("TableCaption", "Table Caption", kn + sp(140, 0) + c, sz(16)), st("TableText", "Table Text", sp(15, 15), sz(16)),
            st("Code", "Code", "", '<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>' + sz(15)),
            st("Reference", "Reference", sp(0, 30) + '<w:ind w:left="360" w:hanging="360"/>', sz(16)),
            st("Gap", "Gap", '<w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/>', sz(2))]) + "</w:styles>"


def write_docx(p, out):
    I = lambda t, **k: d_inline(p, t, **k)
    media, rels, b = [], [], [para("Title", I(p.meta.get("title", "")))]
    au = authors_of(p)
    if len(au) == 1:
        b += [para("Author", I(au[0]["name"]))] + [para("Affiliation", I(v, i=k in ("affiliation", "organization"))) for k, v in author_lines(au[0])]
    for s in range(0, len(au) if len(au) > 1 else 0, 3):
        g = au[s:s + 3]
        w = 10440 // len(g)
        cells = "".join('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>%s%s</w:tc>' % (w, para("Author", I(a["name"])), "".join(
            para("Affiliation", I(v, i=k in ("affiliation", "organization"))) for k, v in author_lines(a))) for a in g)
        b.append('<w:tbl><w:tblPr><w:tblW w:w="10440" w:type="dxa"/><w:tblLayout w:type="fixed"/></w:tblPr><w:tblGrid>%s</w:tblGrid><w:tr>%s</w:tr></w:tbl>' % (
            '<w:gridCol w:w="%d"/>' % w * len(g), cells))
    b += ['<w:p><w:pPr><w:spacing w:after="120"/>%s</w:pPr></w:p>' % sect(1),
          para("Abstract", run("Abstract", i=1) + run("—") + I(p.abstract))]
    if p.meta.get("keywords"):
        b.append(para("Abstract", run("Index Terms", i=1) + run("—") + I(", ".join(p.meta["keywords"]) + ".")))
    for x in p.blocks:
        t = x["t"]
        if t == "h":
            lv, n = min(3, x["level"]), x["num"]
            b.append(para("Heading%d" % lv, run(n + (") " if lv == 3 else ". ") if n else "") + I(x["text"])))
        elif t == "p":
            b.append(para("BodyText1", I(x["text"])))
        elif t == "list":
            for n, it in enumerate(x["items"], 1):
                b.append(para("ListItem", run("%d) " % n if x["ordered"] else "•  ") + I(it)))
        elif t == "eq":
            b.append(para("Equation", "<w:r><w:tab/></w:r>" + mathconv.to_omml(x["tex"]) + "<w:r><w:tab/></w:r>" + run("(%s)" % x["num"])))
        elif t == "code":
            b += [para("Code", run(l)) for l in x["text"].split("\n")]
        elif t in ("fig", "tab"):
            if x["wide"]:
                b.append(brk(2))
            if t == "fig":
                f = img_path(p, x["src"])
                pw, ph = image_size(f)
                wi = min(FULL if x["wide"] else COL, pw / 300.0 if pw >= 600 else COL)
                cx, cy = int(wi * 914400), int(wi * ph / pw * 914400)
                n = len(media) + 1
                ext = "png" if f.lower().endswith("png") else "jpeg"
                media.append(("word/media/image%d.%s" % (n, ext), f))
                rels.append('<Relationship Id="rIdImg%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image%d.%s"/>' % (n, n, ext))
                alt = escape(p.plain(x["caption"]))
                b.append(para("Figure", '<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="%d" cy="%d"/><wp:docPr id="%d" name="Figure %d" descr="%s"/>'
                              '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="%d" name="Figure %d"/><pic:cNvPicPr/></pic:nvPicPr>'
                              '<pic:blipFill><a:blip r:embed="rIdImg%d"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                              '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>' % (cx, cy, n, n, alt, n, n, n, cx, cy)))
                b.append(para("Caption", run("Fig. %s. " % x["num"]) + I(x["caption"])))
            else:
                b.append(para("TableCaption", run("TABLE " + x["num"])))
                b.append(para("TableCaption", I(x["caption"], sc=1), '<w:spacing w:before="0" w:after="60"/>'))
                nc, tw = num_cols(x), 10440 if x["wide"] else 5040
                # Share the width by the longest content in each column.
                need = [max(4, max(len(p.plain(r[j])) for r in [x["head"]] + x["rows"])) for j in range(len(x["head"]))]
                need = [min(q, 40) for q in need]
                ws = [int(tw * q / sum(need)) for q in need]

                def row(r, head):
                    cs = "".join('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc>' % (
                        ws[j], '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:color="000000"/></w:tcBorders>' if head else "",
                        para("TableText", I(c, b=1) if head else I(c), '<w:jc w:val="%s"/>' % ("right" if nc[j] else "left"))) for j, c in enumerate(r))
                    return "<w:tr><w:trPr><w:cantSplit/>%s</w:trPr>%s</w:tr>" % ("<w:tblHeader/>" if head else "", cs)
                b.append('<w:tbl><w:tblPr><w:tblW w:w="%d" w:type="dxa"/><w:tblBorders><w:top w:val="single" w:sz="8" w:color="000000"/><w:bottom w:val="single" w:sz="8" w:color="000000"/></w:tblBorders>'
                         '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="60" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>%s</w:tblGrid>%s%s</w:tbl>' % (
                             tw, "".join('<w:gridCol w:w="%d"/>' % q for q in ws), row(x["head"], True), "".join(row(r, False) for r in x["rows"])))
                b.append('<w:p><w:pPr><w:spacing w:after="80" w:line="120" w:lineRule="exact"/></w:pPr></w:p>')
            if x["wide"]:
                b.append(brk(1))
    refs = p.ref_list()
    if refs:
        b.append(para("Heading1", run("References")))
        for n, r in enumerate(refs, 1):
            b.append(para("Reference", run("[%d]" % n) + "<w:r><w:tab/></w:r>" + "".join(run(s, i=it) for s, it in ieee_ref(r) if s)))
    doc = XML + "<w:document %s><w:body>%s%s</w:body></w:document>" % (NS, "".join(b), sect(2))
    R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", XML + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/>'
                   + "".join('<Override PartName="/%s" ContentType="application/vnd.openxmlformats-%s+xml"/>' % q for q in (
                       ("word/document.xml", "officedocument.wordprocessingml.document.main"), ("word/styles.xml", "officedocument.wordprocessingml.styles"),
                       ("word/settings.xml", "officedocument.wordprocessingml.settings"), ("docProps/core.xml", "package.core-properties"))) + "</Types>")
        z.writestr("_rels/.rels", XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="%s/officeDocument" Target="word/document.xml"/>'
                   '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>' % R)
        z.writestr("word/_rels/document.xml.rels", XML + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="%s/styles" Target="styles.xml"/>'
                   '<Relationship Id="rId2" Type="%s/settings" Target="settings.xml"/>%s</Relationships>' % (R, R, "".join(rels)))
        z.writestr("docProps/core.xml", XML + '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>%s</dc:title></cp:coreProperties>' % escape(p.plain(p.meta.get("title", ""))))
        z.writestr("word/settings.xml", XML + '<w:settings %s><w:autoHyphenation/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>' % NS)
        z.writestr("word/styles.xml", styles())
        z.writestr("word/document.xml", doc)
        for name, f in media:
            z.write(f, name)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paper")
    ap.add_argument("--refs")
    ap.add_argument("--format", required=True, choices=["docx", "pdf", "latex"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--engine", choices=["auto", "latex", "browser"], default="auto", help="PDF only")
    a = ap.parse_args()
    try:
        p = Paper(a.paper, a.refs)
        os.makedirs(a.out, exist_ok=True)
        if a.format == "docx":
            out = os.path.join(a.out, "paper.docx")
            write_docx(p, out)
        elif a.format == "latex":
            d = os.path.join(a.out, "paper-latex")
            write_latex(p, d)
            out = d + ".zip"
            with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
                for r, _, fs in os.walk(d):
                    for f in fs:
                        q = os.path.join(r, f)
                        z.write(q, os.path.relpath(q, d))
            print("Wrote %s/ (compile with pdfLaTeX, or upload the zip to Overleaf)" % d)
        else:
            out = os.path.join(a.out, "paper.pdf")
            how = None
            if a.engine != "browser" and pdf_latex(p, out):
                how = "LaTeX"
            elif a.engine != "latex" and pdf_browser(p, out):
                how = "browser"
            if not how:
                raise PaperError("No PDF engine worked. Install Tectonic (https://tectonic-typesetting.github.io) or Chrome, or deliver docx or latex.")
            print("PDF made with: " + how)
        print("Wrote " + out)
    except (PaperError, mathconv.MathError) as e:
        sys.exit("ERROR: %s" % e)


if __name__ == "__main__":
    main()
