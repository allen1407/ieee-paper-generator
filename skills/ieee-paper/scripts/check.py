#!/usr/bin/env python3
"""Check a paper.

  check.py style paper.md                         humanizer checks
  check.py guard before.md after.md               facts unchanged by editing
  check.py all paper.md --refs R --evidence E --project DIR --pdf P --limit 6 --report report.md
"""
import argparse
import ast
import json
import operator
import os
import re
import statistics
import subprocess
import sys
from collections import Counter

import refs as refmod
from paperlib import Paper, PaperError, image_size, inline, walk

PHRASES = [r"delv(?:e|es|ing)", r"leverag(?:e|es|ed|ing)", r"utili[sz](?:e|es|ed|ing)", r"pivotal", r"paramount", r"crucial(?:ly)?",
           r"seamless(?:ly)?", r"cutting-edge", r"groundbreaking", r"game-chang\w+", r"myriad", r"plethora", r"tapestry", r"realm",
           r"landscape", r"testament", r"underscor(?:e|es|ed|ing)", r"showcas(?:e|es|ed|ing)", r"foster(?:s|ed|ing)?", r"harness(?:es|ed|ing)?",
           r"unlock(?:s|ed|ing)?", r"empower(?:s|ed|ing)?", r"holistic(?:ally)?", r"meticulous(?:ly)?", r"intricate", r"multifaceted",
           r"ever-(?:evolving|growing|changing)", r"rapidly (?:evolving|growing)", r"in today's", r"in recent years", r"in the era of",
           r"it is (?:worth noting|important to note|noteworthy)", r"plays? an? \w+ role", r"in order to", r"due to the fact that",
           r"state-of-the-art", r"comprehensive(?:ly)?", r"novel", r"notably", r"in conclusion", r"overall,", r"robust(?:ly|ness)?",
           r"not only\b.{1,80}\bbut also", r"this (?:section|paper) (?:discusses|delves|explores)", r"facilitat(?:e|es|ed|ing)",
           r"pav(?:e|es|ing) the way", r"sheds? light", r"a wide range of", r"significantly"]
PH = re.compile(r"\b(?:%s)" % "|".join(PHRASES), re.I)
LINK = re.compile(r"^(moreover|furthermore|additionally|consequently|therefore|thus|hence|however|in addition|besides|notably|specifically|importantly)\b", re.I)
TRAIL = re.compile(r",\s+(?:thereby |thus )?(?:highlighting|ensuring|underscoring|emphasi[sz]ing|demonstrating|showcasing|reflecting|enabling|making it|leading to|resulting in|contributing to)\b", re.I)
CONTR = re.compile(r"\b(?:\w+n't|(?:it|that|there|what|here)'s|(?:we|they|you)'(?:re|ve|ll)|I'm|let's)\b", re.I)


def sentences(t):
    t = re.sub(r"\b(e\.g|i\.e|et al|vs|cf|Fig|Eq|Sec|No|approx|resp|Dr|Prof)\.", r"\1<D>", t)
    return [s.replace("<D>", ".").strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\[“\"$])", t) if s.strip()]


def is_ack(p):
    """Set of paragraph texts inside the acknowledgment."""
    out, on = set(), False
    for x in p.blocks:
        if x["t"] == "h":
            on = x["text"].lower().startswith("acknowledg")
        elif on and x["t"] == "p":
            out.add(x["text"])
    return out


def style(p):
    out, ack = [], is_ack(p)
    paras = [p.abstract] + [x["text"] for x in p.blocks if x["t"] == "p" and x["text"] not in ack] + [i for x in p.blocks if x["t"] == "list" for i in x["items"]]
    plain = [p.plain(t) for t in paras]
    words = sum(len(t.split()) for t in plain) or 1
    hits = []
    for t in plain:
        for m in PH.finditer(t):
            hits.append((m.group(0).lower(), t[max(0, m.start() - 35):m.end() + 35]))
        for m in TRAIL.finditer(t):
            hits.append((m.group(0).strip(", ").lower() + " (trailing clause)", t[max(0, m.start() - 35):m.end() + 35]))
    rate = 1000.0 * len(hits) / words
    lv = "FAIL" if rate > 5 else "WARN" if hits else "PASS"
    out.append((lv, "Stock phrases: %d in %d words%s" % (len(hits), words, "" if not hits else ":")))
    out += [("    ", "%s  |  ...%s..." % h) for h in hits[:25]]
    dash = sum(t.count("—") + len(re.findall(r"\s--\s", t)) for t in plain)
    out.append(("PASS" if dash <= 2 else "FAIL", "Em dashes in prose: %d (aim for 2 or fewer)" % dash))
    con = [m.group(0) for t in plain for m in CONTR.finditer(t.replace("’", "'"))]
    out.append(("FAIL" if con else "PASS", "Contractions: %s" % (", ".join(sorted(set(con))) or "none")))
    sents = [s for t in plain for s in sentences(t)]
    ln = [len(s.split()) for s in sents]
    if len(ln) >= 15:
        cv = statistics.pstdev(ln) / statistics.mean(ln)
        out.append(("PASS" if cv >= 0.35 else "FAIL", "Sentence length: average %.0f words, variation %.2f (aim for 0.35 or more)" % (statistics.mean(ln), cv)))
        lk = sum(bool(LINK.match(s)) for s in sents) / len(sents)
        out.append(("PASS" if lk <= 0.08 else "FAIL", "Sentences opening with a connector: %.0f%% (aim for 8%% or less)" % (100 * lk)))
    long = [s for s in sents if len(s.split()) > 45]
    out.append(("WARN" if long else "PASS", "Sentences over 45 words: %d" % len(long)))
    out += [("    ", s[:140] + "...") for s in long[:5]]
    run_ = []
    for t in plain:
        f = [re.sub(r"\W", "", s.split()[0]).lower() for s in sentences(t)]
        run_ += [w for i, w in enumerate(f[:-2]) if f[i] == f[i + 1] == f[i + 2] and w not in ("the", "a", "an")]
    out.append(("WARN" if run_ else "PASS", "Three sentences in a row with the same first word: %s" % (", ".join(run_) or "none")))
    dup = [s for s, n in Counter(s.lower() for s in sents if len(s.split()) > 6).items() if n > 1]
    out.append(("FAIL" if dup else "PASS", "Repeated sentences: %d" % len(dup)))
    return out


NUM = re.compile(r"(?<![\w.])[-−]?\d+(?:,\d{3})+(?:\.\d+)?|(?<![\w.])[-−]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def facts(p):
    c = Counter()
    for _, t in p.texts():
        for tok in walk(inline(t)):
            if tok[0] == "math":
                c["equation " + re.sub(r"\s", "", tok[1])] += 1
            elif tok[0] == "cite":
                for k in tok[1]:
                    c["citation @" + k] += 1
            elif tok[0] == "ref":
                c["reference @%s:%s" % tok[1:]] += 1
            elif tok[0] in ("text", "code", "todo"):
                for n in NUM.findall(tok[1]):
                    c["number " + n] += 1
    for x in p.blocks:
        if x["t"] == "eq":
            c["equation " + re.sub(r"\s", "", x["tex"])] += 1
        if x["t"] == "code":
            c["code " + x["text"]] += 1
    return c


def guard(a, b):
    A, B = facts(Paper(a)), facts(Paper(b))
    lost, new = A - B, B - A
    if not lost and not new:
        return [("PASS", "Every number, citation, equation and cross-reference is unchanged")]
    return [("FAIL", "Removed: %s (x%d)" % x) for x in lost.items()] + [("FAIL", "Added: %s (x%d)" % x) for x in new.items()]


def fval(s):
    return float(s.replace(",", "").replace("−", "-"))


def places(s):
    s = s.replace(",", "").lower()
    return len(s.split(".")[1].split("e")[0]) if "." in s else 0


def rounds_to(full, shown):
    """True if `full` rounds to the printed `shown`."""
    try:
        f, s = fval(full), fval(shown)
    except ValueError:
        return False
    return f == s or (places(shown) > 0 or abs(s) >= 10) and abs(f - s) <= 0.5 * 10 ** -places(shown) * (1 + 1e-6)


def arith(e):
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.USub: operator.neg}
    used = []

    def go(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            used.append(repr(n.value))
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](go(n.left), go(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in ops:
            return ops[type(n.op)](go(n.operand))
        raise ValueError("only + - * / and numbers are allowed")
    return go(ast.parse(e, mode="eval").body), used


def evidence(p, path, project):
    if not path or not os.path.exists(path):
        return [("WARN", "No evidence file given, so measured numbers were not traced")]
    with open(path, encoding="utf-8") as f:
        ev = json.load(f)
    out, good, bases, cache = [], [], [], {}
    roots = [project or ".", os.path.dirname(os.path.dirname(os.path.abspath(path))), os.path.dirname(os.path.abspath(path))]
    for e in ev:
        v = str(e.get("value", ""))
        if "derived" in e:
            continue
        m = re.match(r"(.+?)(?::(\d+))?$", e.get("source", ""))
        f = m and next((q for q in (os.path.join(r, m.group(1)) for r in roots) if os.path.isfile(q)), None)
        if not f:
            out.append(("FAIL", "Evidence %s (%s): source not found: %s" % (v, e.get("claim"), e.get("source"))))
            continue
        if f not in cache:
            with open(f, encoding="utf-8", errors="replace") as fh:
                cache[f] = fh.read(20_000_000)
        t = cache[f]
        if m.group(2):
            n = int(m.group(2))
            t = "\n".join(t.split("\n")[max(0, n - 3):n + 2])
        if any(rounds_to(x, v) for x in set(re.findall(r"[-−]?\d+(?:,\d{3})+(?:\.\d+)?|[-−]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", t))):
            good.append(v)
            bases.append(v)
        else:
            out.append(("FAIL", "Evidence %s (%s): that value is not in %s" % (v, e.get("claim"), e["source"])))
    for e in ev:
        if "derived" not in e:
            continue
        try:
            r, used = arith(e["derived"])
        except Exception as x:
            out.append(("FAIL", "Evidence %s: bad arithmetic: %s" % (e["value"], x)))
            continue
        loose = [u for u in used if fval(u) not in (1, 2, 100, 1000) and not any(rounds_to(b, u) or rounds_to(u, b) for b in bases)]
        if loose:
            out.append(("FAIL", "Evidence %s: %s not backed by a source" % (e["value"], ", ".join(loose))))
        elif not rounds_to(repr(r), str(e["value"])):
            out.append(("FAIL", "Evidence %s: the arithmetic gives %.6g" % (e["value"], r)))
        else:
            good.append(str(e["value"]))
    ack, bad, seen = is_ack(p), [], 0
    for kind, t in p.texts():
        if t in ack or kind == "h":
            continue
        for s in ([t] if kind == "cell" else sentences(t)):
            toks = list(walk(inline(s)))
            if any(k[0] == "cite" for k in toks):
                continue  # the number belongs to the cited work
            txt = " ".join(k[1] for k in toks if k[0] in ("text", "math"))
            txt = re.sub(r"[_^]\{[^}]*\}|[_^]\w", " ", txt).replace("\\", " ")
            for m in NUM.finditer(txt):
                n = m.group(0)
                if re.match(r"\s*(?:%|percent)\s*(?:bootstrap |credible )?(?:confidence|interval|CI\b)", txt[m.end():], re.I):
                    continue  # a confidence level, not a measurement
                pct = txt[m.end():m.end() + 9].lstrip().lower().startswith(("%", "percent"))
                v = fval(n)
                if "." not in n and not pct and (abs(v) <= 12 or 1950 <= v <= 2035 and "," not in n):
                    continue
                seen += 1
                if not any(rounds_to(g, n) or rounds_to(g, n.lstrip("-−")) for g in good):
                    bad.append((n, s))
    out.append(("FAIL" if bad else "PASS", "Numbers traced to evidence: %d of %d" % (seen - len(bad), seen)))
    out += [("    ", "%s  |  %s" % (n, p.plain(s)[:130])) for n, s in bad[:30]]
    return out


def overlap(p, refs, project, extra):
    """Shared 8-word runs between the paper and each source we hold."""
    N = 8
    tok = lambda t: re.findall(r"[a-z0-9]+", t.lower())
    src = {"abstract of @" + k: r.get("abstract", "") for k, r in refs.items()}
    paths = list(extra or [])
    if project:
        for d, ds, fs in os.walk(project):
            ds[:] = [x for x in ds if not x.startswith(".") and x not in ("node_modules", "venv", "ieee-paper-output", "site-packages")]
            paths += [os.path.join(d, f) for f in fs if f.lower().endswith((".md", ".rst", ".txt", ".tex")) and os.path.getsize(os.path.join(d, f)) < 2e6]
    for f in paths[:500]:
        with open(f, encoding="utf-8", errors="replace") as fh:
            src[os.path.relpath(f, project) if project else f] = fh.read()
    ack = is_ack(p)
    body = tok(" ".join(re.sub(r"“[^”]*”|\"[^\"]*\"", " ", p.plain(t)) for k, t in p.texts() if k in ("abstract", "p", "li", "caption") and t not in ack))
    hit, found = set(), []
    for name, t in src.items():
        w = tok(t)
        g = {tuple(w[i:i + N]) for i in range(len(w) - N + 1)}
        i = 0
        while i <= len(body) - N:
            if tuple(body[i:i + N]) in g:
                j = i
                while j <= len(body) - N and tuple(body[j:j + N]) in g:
                    j += 1
                hit.update(range(i, j + N - 1))
                found.append((name, " ".join(body[i:j + N - 1])))
                i = j + N - 1
            else:
                i += 1
    pc = 100.0 * len(hit) / max(1, len(body))
    lv = "FAIL" if pc > 5 else "WARN" if found else "PASS"
    return [(lv, "Text overlap with %d gathered sources: %.1f%% of words. This is not a full plagiarism check." % (len(src), pc))] + [
        ("    ", "%s  |  %s" % (n, t[:160])) for n, t in found[:15]]


def pdf_pages(f):
    try:
        r = subprocess.run(["pdfinfo", f], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        m = re.search(rb"Pages:\s+(\d+)", r.stdout)
        if m:
            return int(m.group(1))
    except OSError:
        pass
    with open(f, "rb") as fh:
        d = fh.read()
    n = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", d))
    return n or max([int(x) for x in re.findall(rb"/Count\s+(\d+)", d)] or [0])


def fmt(p, pdf, limit):
    out = []
    add = lambda ok, good, bad, lv="FAIL": out.append(("PASS", good) if ok else (lv, bad))
    title = p.plain(p.meta.get("title", ""))
    add(0 < len(title.split()) <= 15, "Title: %d words" % len(title.split()), "Title is %d words; aim for 15 or fewer" % len(title.split()), "WARN")
    ab = p.plain(p.abstract)
    n = len(ab.split())
    add(150 <= n <= 250, "Abstract: %d words" % n, "Abstract is %d words; IEEE range is 150 to 250" % n)
    bad = {t[0] for t in walk(inline(p.abstract))} & {"cite", "ref", "math"}
    add(not bad and "\n\n" not in p.abstract, "Abstract is one paragraph with no citations or equations",
        "Abstract must be one paragraph without citations, equations or cross-references (found: %s)" % (", ".join(bad) or "several paragraphs"))
    kw = p.meta.get("keywords", [])
    add(3 <= len(kw) <= 10, "Index terms: %d" % len(kw), "Give 3 to 10 index terms (now %d)" % len(kw))
    add([k.lower() for k in kw] == sorted(k.lower() for k in kw), "Index terms are alphabetical", "Put the index terms in alphabetical order", "WARN")
    heads = [x["text"].lower() for x in p.blocks if x["t"] == "h" and x["level"] == 1]
    for want in ("introduction", "conclusion"):
        add(any(want in h for h in heads), "Has a section: %s" % want, "No %s section" % want)
    counts, cur = {}, None
    for x in p.blocks:
        if x["t"] == "h" and x["level"] == 1:
            cur = x["text"]
        elif x["t"] == "h" and x["level"] == 2:
            counts[cur] = counts.get(cur, 0) + 1
    one = [k for k, v in counts.items() if v == 1]
    add(not one, "No section has a lone subsection", "Only one subsection in: %s" % ", ".join(one), "WARN")
    used = set()
    for _, t in p.texts():
        for tok in walk(inline(t)):
            if tok[0] == "ref":
                used.add("%s:%s" % tok[1:])
                p.label(tok[1], tok[2])
    lost = ["%s %s" % ({"fig": "Fig.", "tab": "Table"}[x["t"]], x["num"]) for x in p.blocks if x["t"] in ("fig", "tab") and x.get("label") not in used]
    add(not lost, "Every figure and table is mentioned in the text", "Never mentioned in the text: %s" % ", ".join(lost))
    for x in p.blocks:
        if x["t"] == "fig":
            f = os.path.join(p.dir, x["src"])
            if not os.path.exists(f):
                out.append(("FAIL", "Missing image: " + x["src"]))
            else:
                w = image_size(f)[0]
                dpi = w / (7.16 if x["wide"] else 3.5)
                add(dpi >= 295 or w >= 1000, "Fig. %s resolution is fine" % x["num"], "Fig. %s is about %d dpi; use 300 or more" % (x["num"], dpi), "WARN")
    miss = [k for k in p.cites if k not in p.refs]
    add(not miss, "All %d cited works are in the reference file" % len(p.cites), "Cited but not in refs.json: %s" % ", ".join(miss))
    add(len(p.cites) >= 10, "Reference count: %d" % len(p.cites), "Only %d references; most papers need more" % len(p.cites), "WARN")
    ack = " ".join(is_ack(p))
    add(bool(re.search(r"\bAI\b|Claude|GPT|Gemini|language model", ack)), "AI-use disclosure is present", "Acknowledgment has no AI-use disclosure, which IEEE asks for")
    todo = [t[1] for a in p.meta.get("authors", [{"name": "[[TODO: authors]]"}]) for v in a.values() for t in inline(v) if t[0] == "todo"]
    todo += [t[1] for _, s in p.texts() for t in walk(inline(s)) if t[0] == "todo"]
    add(not todo, "No placeholders left", "The author must fill in: %s" % "; ".join(dict.fromkeys(todo)), "WARN")
    if pdf and os.path.exists(pdf):
        n = pdf_pages(pdf)
        add(0 < n <= limit, "Length: %d of %d pages" % (n, limit), "Length: %d pages, limit is %d" % (n, limit))
    else:
        out.append(("WARN", "No PDF given, so the page count was not checked"))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("style")
    s.add_argument("paper")
    s = sp.add_parser("guard")
    s.add_argument("before")
    s.add_argument("after")
    s = sp.add_parser("all")
    s.add_argument("paper")
    s.add_argument("--refs", required=True)
    for a in ("evidence", "project", "pdf", "report"):
        s.add_argument("--" + a)
    s.add_argument("--source", action="append", help="extra text file to compare for overlap")
    s.add_argument("--limit", type=int, default=6)
    s.add_argument("--offline", action="store_true", help="skip looking references up")
    a = ap.parse_args()
    try:
        if a.cmd == "style":
            parts = [("Writing style", style(Paper(a.paper)))]
        elif a.cmd == "guard":
            parts = [("Facts", guard(a.before, a.after))]
        else:
            p = Paper(a.paper, a.refs)
            cited = {k: p.refs[k] for k in p.cites if k in p.refs}
            parts = [("Format", fmt(p, a.pdf, a.limit)),
                     ("References", [("WARN", "Not checked (offline)")] if a.offline else refmod.verify(cited)),
                     ("Numbers", evidence(p, a.evidence, a.project)),
                     ("Overlap", overlap(p, cited, a.project, a.source)), ("Writing style", style(p))]
    except (PaperError, ValueError, OSError) as e:
        sys.exit("ERROR: %s" % e)
    c = Counter(l for _, r in parts for l, _ in r)
    text = "# Paper check\n\n%d failed, %d warnings, %d passed\n" % (c["FAIL"], c["WARN"], c["PASS"])
    for name, r in parts:
        text += "\n## %s\n\n" % name + "\n".join(("  - " + m) if l == "    " else "- **%s** %s" % (l, m) for l, m in r) + "\n"
    if a.cmd == "all":
        text += ("\n## Before you submit\n\n- Read the whole paper and confirm every claim. You are responsible for it as the author.\n"
                 "- Run your institution's or publisher's similarity checker. The overlap figure above covers only the sources gathered here.\n"
                 "- Confirm the page limit and AI policy of the venue you are submitting to.\n")
        if a.report:
            with open(a.report, "w", encoding="utf-8") as f:
                f.write(text)
    print(text)
    return 1 if c["FAIL"] else 0



if __name__ == "__main__":
    sys.exit(main())
