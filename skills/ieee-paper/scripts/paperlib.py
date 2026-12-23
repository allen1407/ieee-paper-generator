"""Parses paper.md into blocks, numbers everything, and formats IEEE references."""
import json
import os
import re

UNNUMBERED = {"acknowledgment", "acknowledgments", "acknowledgement", "acknowledgements"}


class PaperError(ValueError):
    pass


def roman(n):
    out = ""
    for v, s in ((100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while n >= v:
            out += s
            n -= v
    return out


INLINE = re.compile(
    r"(?P<esc>\\[$*`\[\]_@\\])"
    r"|(?P<todo>\[\[TODO:?\s*(?P<todot>.*?)\]\])"
    r"|(?P<code>`(?P<codet>[^`]+)`)"
    r"|(?P<math>\$(?P<matht>(?:\\.|[^$\\])+)\$)"
    r"|(?P<cite>\[(?P<citet>@[\w:.\-/]+(?:\s*[;,]\s*@[\w:.\-/]+)*)\])"
    r"|(?P<ref>@(?P<refk>fig|tab|eq|sec):(?P<refid>[\w\-]+))"
    r"|(?P<bold>\*\*(?P<boldt>.+?)\*\*)"
    r"|(?P<ital>\*(?P<italt>(?=[^*\s])(?:[^*]|\*\*[^*]+\*\*)+?)(?<=\S)\*(?!\*))"
    r"|(?P<link>\[(?P<linkt>[^\]]+)\]\((?P<linku>[^)\s]+)\))", re.S)


def inline(s):
    out, pos = [], 0
    for m in INLINE.finditer(s):
        if m.start() > pos:
            out.append(("text", s[pos:m.start()]))
        k = m.lastgroup
        if m.group("esc"):
            out.append(("text", m.group("esc")[1:]))
        elif m.group("todo"):
            out.append(("todo", m.group("todot")))
        elif m.group("code"):
            out.append(("code", m.group("codet")))
        elif m.group("math"):
            out.append(("math", m.group("matht")))
        elif m.group("cite"):
            out.append(("cite", [c.strip().lstrip("@") for c in re.split(r"[;,]", m.group("citet"))]))
        elif m.group("ref"):
            out.append(("ref", m.group("refk"), m.group("refid")))
        elif m.group("bold"):
            out.append(("b", inline(m.group("boldt"))))
        elif m.group("ital"):
            out.append(("i", inline(m.group("italt"))))
        elif m.group("link"):
            out.append(("link", m.group("linkt"), m.group("linku")))
        pos = m.end()
    if pos < len(s):
        out.append(("text", s[pos:]))
    return out


def minus(s):
    """A hyphen in front of a number, as in "-0.3", becomes a minus sign."""
    return re.sub(r"(?<![\w.\-–—)\]])-(?=\.?\d)", "−", s)


def smart(s):
    """Typographic quotes and minus signs for the Word and browser output."""
    s = minus(s)
    s = re.sub(r'"([^"]*)"', r"“\1”", s)
    return re.sub(r"(?<=\w)'", "’", s)


def walk(tokens):
    for t in tokens:
        yield t
        if t[0] in "bi" and isinstance(t[1], list):
            yield from walk(t[1])


ATTR = re.compile(r"\s*\{(#[\w\-]+:[\w\-]+)?\s*((?:\.\w+\s*)*)\}\s*$")


def _attr(s):
    m = ATTR.search(s)
    if not m or not (m.group(1) or m.group(2)):
        return s.strip(), None, False
    return s[:m.start()].strip(), (m.group(1) or "").lstrip("#") or None, ".wide" in m.group(2)


def _cells(line):
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    # Pipes inside $...$ belong to the maths, not the table.
    cells, cur, math, i = [], "", False, 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            cur += s[i + 1] if s[i + 1] == "|" and not math else s[i:i + 2]
            i += 2
            continue
        if c == "$":
            math = not math
        if c == "|" and not math:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += c
        i += 1
    return cells + [cur.strip()]


class Paper:
    def __init__(self, path, refs_path=None):
        self.path = os.path.abspath(path)
        self.dir = os.path.dirname(self.path)
        with open(path, encoding="utf-8") as f:
            raw = f.read().replace("\r\n", "\n")
        m = re.match(r"\s*---\s*\n(.*?)\n---\s*\n", raw, re.S)
        if not m:
            raise PaperError("paper.md must start with JSON settings between --- lines")
        try:
            self.meta = json.loads(m.group(1))
        except ValueError as e:
            raise PaperError("Settings are not valid JSON: %s" % e)
        self.body = re.sub(r"<!--.*?-->", "", raw[m.end():], flags=re.S)
        self.refs = {}
        if refs_path:
            with open(refs_path, encoding="utf-8") as f:
                self.refs = json.load(f)
        self.blocks, self.abstract = [], ""
        self.labels, self.cites = {}, []
        self._parse()
        self._number()

    def _parse(self):
        lines, i, b = self.body.split("\n"), 0, []
        cap = None
        while i < len(lines):
            l = lines[i]
            s = l.strip()
            if not s:
                i += 1
            elif s.startswith("```"):
                j = i + 1
                while j < len(lines) and not lines[j].strip().startswith("```"):
                    j += 1
                b.append({"t": "code", "text": "\n".join(lines[i + 1:j])})
                i = j + 1
            elif re.match(r"#{1,4}\s", s):
                lvl = len(s) - len(s.lstrip("#"))
                text, lab, _ = _attr(s[lvl:])
                b.append({"t": "h", "level": max(1, lvl - 1), "text": text, "label": lab})
                i += 1
            elif s.startswith("$$"):
                buf = s
                while buf.count("$$") < 2 and i + 1 < len(lines):
                    i += 1
                    buf += " " + lines[i].strip()
                m = re.match(r"\$\$(.*?)\$\$(.*)$", buf, re.S)
                if not m:
                    raise PaperError("Unclosed $$ equation: %s" % buf[:60])
                b.append({"t": "eq", "tex": m.group(1).strip(), "label": _attr(" " + m.group(2))[1]})
                i += 1
            elif s.startswith("!["):
                m = re.match(r"!\[(.*)\]\(([^)]+)\)(.*)$", s)
                if not m:
                    raise PaperError("Bad figure line: %s" % s[:80])
                _, lab, wide = _attr(" " + m.group(3))
                b.append({"t": "fig", "caption": m.group(1).strip(), "src": m.group(2), "label": lab, "wide": wide})
                i += 1
            elif re.match(r"Table:\s", s):
                cap = _attr(s[6:])
                i += 1
            elif s.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append(_cells(lines[i]))
                    i += 1
                if len(rows) < 2 or not all(re.match(r":?-+:?$", c) for c in rows[1]):
                    raise PaperError("Table needs a |---| line under its header: %s" % rows[0])
                n = len(rows[0])
                for r in rows[2:]:
                    if len(r) != n:
                        raise PaperError("Table row has %d cells, header has %d: %s" % (len(r), n, r))
                if not cap:
                    raise PaperError("Table has no 'Table: caption {#tab:id}' line above it: %s" % rows[0])
                b.append({"t": "tab", "caption": cap[0], "label": cap[1], "wide": cap[2], "head": rows[0], "rows": rows[2:]})
                cap = None
            elif re.match(r"([-*]|\d+[.)])\s", s):
                ordered, items = s[0].isdigit(), []
                while i < len(lines):
                    q = lines[i].strip()
                    m = re.match(r"([-*]|\d+[.)])\s+(.*)", q)
                    if m and m.group(1)[0].isdigit() == ordered:
                        items.append(m.group(2))
                    elif q and lines[i][:1].isspace() and items:
                        items[-1] += " " + q
                    else:
                        break
                    i += 1
                b.append({"t": "list", "ordered": ordered, "items": items})
            else:
                buf = [s]
                i += 1
                while i < len(lines) and lines[i].strip() and not re.match(
                        r"\s*(#{1,4}\s|\$\$|!\[|\||```|Table:\s|[-*]\s|\d+[.)]\s)", lines[i]):
                    buf.append(lines[i].strip())
                    i += 1
                b.append({"t": "p", "text": " ".join(buf)})
        # Pull the abstract out
        out, in_abs = [], False
        for x in b:
            if x["t"] == "h":
                in_abs = x["level"] == 1 and x["text"].lower() == "abstract"
                if in_abs:
                    continue
            if in_abs and x["t"] == "p":
                self.abstract += ("\n\n" if self.abstract else "") + x["text"]
            elif in_abs:
                raise PaperError("The abstract may contain only text")
            else:
                out.append(x)
        self.blocks = out

    def texts(self, captions=True):
        """(kind, text) for every piece of prose, in reading order."""
        yield "abstract", self.abstract
        for x in self.blocks:
            if x["t"] in ("p", "h"):
                yield x["t"], x["text"]
            elif x["t"] == "list":
                for it in x["items"]:
                    yield "li", it
            elif x["t"] in ("fig", "tab"):
                if captions:
                    yield "caption", x["caption"]
                if x["t"] == "tab":
                    for r in [x["head"]] + x["rows"]:
                        for c in r:
                            yield "cell", c

    def _number(self):
        sec = sub = subsub = fig = tab = eq = 0
        for x in self.blocks:
            t = x["t"]
            if t == "h":
                if x["level"] == 1:
                    if x["text"].lower() in UNNUMBERED:
                        x["num"] = ""
                        continue
                    if x["text"].lower() == "references":
                        raise PaperError("Remove the References section; it is generated")
                    sec += 1
                    sub = subsub = 0
                    x["num"], full = roman(sec), roman(sec)
                elif x["level"] == 2:
                    sub += 1
                    subsub = 0
                    x["num"], full = chr(64 + sub), "%s-%s" % (roman(sec), chr(64 + sub))
                else:
                    subsub += 1
                    x["num"], full = str(subsub), "%s-%s%d" % (roman(sec), chr(64 + sub), subsub)
                shown = "Section " + full
            elif t == "fig":
                fig += 1
                x["num"], shown = str(fig), "Fig. %d" % fig
            elif t == "tab":
                tab += 1
                x["num"], shown = roman(tab), "Table " + roman(tab)
            elif t == "eq":
                eq += 1
                x["num"], shown = str(eq), "(%d)" % eq
            else:
                continue
            if x.get("label"):
                if x["label"] in self.labels:
                    raise PaperError("Duplicate label %s" % x["label"])
                self.labels[x["label"]] = shown
        for _, text in self.texts():
            for tok in walk(inline(text)):
                if tok[0] == "cite":
                    for k in tok[1]:
                        if k not in self.cites:
                            self.cites.append(k)

    def label(self, kind, ident):
        k = "%s:%s" % (kind, ident)
        if k not in self.labels:
            raise PaperError("Reference to @%s, but nothing has that label" % k)
        return self.labels[k]

    def cite_text(self, keys):
        nums = sorted(self.cites.index(k) + 1 for k in keys)
        out, i = [], 0
        while i < len(nums):
            j = i
            while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
                j += 1
            if j - i >= 2:
                out.append("[%d]–[%d]" % (nums[i], nums[j]))
            else:
                out.extend("[%d]" % n for n in nums[i:j + 1])
            i = j + 1
        return ", ".join(out)

    def plain(self, text):
        """Reader-visible text, with markup resolved."""
        def go(toks):
            o = ""
            for t in toks:
                if t[0] in ("text", "code", "link"):
                    o += t[1]
                elif t[0] in "bi":
                    o += go(t[1])
                elif t[0] == "math":
                    o += t[1]
                elif t[0] == "cite":
                    o += self.cite_text(t[1])
                elif t[0] == "ref":
                    o += self.label(t[1], t[2])
                elif t[0] == "todo":
                    o += "[TODO: %s]" % t[1]
            return o
        return go(inline(text))

    def ref_list(self):
        missing = [k for k in self.cites if k not in self.refs]
        if missing:
            raise PaperError("Cited but not in refs.json: %s. Add them with refs.py." % ", ".join(missing))
        return [self.refs[k] for k in self.cites]


def author_name(a):
    given = re.sub(r"\.", ". ", a.get("given", "")).split()
    ini = " ".join("-".join(p[0].upper() + "." for p in g.split("-") if p) for g in given)
    return (ini + " " + a.get("family", "")).strip()


def ieee_ref(r):
    """Returns [(text, italic)] for one reference."""
    names = [author_name(a) for a in r.get("authors", [])]
    if len(names) > 6:
        who = names[0] + " et al."
    elif len(names) > 2:
        who = ", ".join(names[:-1]) + ", and " + names[-1]
    else:
        who = " and ".join(names)
    title, venue, year = r.get("title", "").rstrip("."), r.get("venue", ""), str(r.get("year", ""))
    t = r.get("type", "article")
    end = "?" if title.endswith("?") else ""
    title = title.rstrip("?")
    pre = who + ", " if who else ""
    if t == "book":
        out = [(pre, 0), (title + end, 1), (". " + ", ".join(x for x in (r.get("publisher", ""), year) if x), 0)]
    elif t in ("web", "software", "dataset"):
        out = [(pre + "“" + title + (end or ",") + "” ", 0), (", ".join(x for x in (venue or r.get("publisher", ""), year) if x), 0)]
        if r.get("url"):
            out.append((". [Online]. Available: " + r["url"], 0))
        if r.get("accessed"):
            out.append((". Accessed: " + r["accessed"], 0))
        return out + [(".", 0)]
    else:
        out = [(pre + "“" + title + (end or ",") + "” ", 0)]
        if r.get("arxiv") and t == "preprint":
            out += [("arXiv preprint", 1), (" arXiv:%s, %s" % (r["arxiv"], year), 0)]
        else:
            if t == "conference":
                out.append(("in ", 0))
                venue = re.sub(r"^Proceedings of (the )?", "Proc. ", venue)
            out.append((venue, 1))
            rest = ""
            if r.get("volume"):
                rest += ", vol. " + r["volume"]
            if r.get("issue"):
                rest += ", no. " + r["issue"]
            pages = r.get("pages", "").replace("--", "-").replace("-", "–")
            if t == "conference" and year:
                rest += ", " + year
            if pages:
                rest += (", pp. " if "–" in pages else ", Art. no. ") + pages
            if t != "conference" and year:
                rest += ", " + year
            out.append((rest, 0))
    if r.get("doi"):
        out.append((", doi: " + r["doi"], 0))
    return out + [(".", 0)]


def image_size(path):
    """Pixel size of a PNG or JPEG."""
    with open(path, "rb") as f:
        d = f.read()
    if d[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(d[16:20], "big"), int.from_bytes(d[20:24], "big")
    if d[:2] == b"\xff\xd8":
        i = 2
        while i < len(d) - 9:
            if d[i] != 0xFF:
                i += 1
                continue
            if 0xC0 <= d[i + 1] <= 0xCF and d[i + 1] not in (0xC4, 0xC8, 0xCC):
                return int.from_bytes(d[i + 7:i + 9], "big"), int.from_bytes(d[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(d[i + 2:i + 4], "big")
    raise PaperError("Use PNG or JPEG images: %s" % path)
