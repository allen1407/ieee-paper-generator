"""Small LaTeX-math parser with MathML (PDF) and OMML (Word) output."""
import re
import unicodedata
from html import escape


class MathError(ValueError):
    pass


GREEK = {n: unicodedata.lookup("GREEK SMALL LETTER " + n.upper()) for n in
         "alpha beta gamma delta zeta eta theta iota kappa mu nu xi pi rho sigma tau upsilon chi psi omega".split()}
GREEK.update({"lambda": "λ", "epsilon": "ϵ", "varepsilon": "ε", "phi": "ϕ", "varphi": "φ", "vartheta": "ϑ",
              "varrho": "ϱ", "varsigma": "ς"})
GREEK_UP = {"Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ",
            "Upsilon": "Υ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω"}
OPS = {"times": "×", "cdot": "⋅", "div": "÷", "pm": "±", "mp": "∓", "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥",
       "ne": "≠", "neq": "≠", "approx": "≈", "equiv": "≡", "sim": "∼", "simeq": "≃", "propto": "∝", "ll": "≪",
       "gg": "≫", "in": "∈", "notin": "∉", "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "cup": "∪", "cap": "∩",
       "setminus": "∖", "emptyset": "∅", "forall": "∀", "exists": "∃", "neg": "¬", "land": "∧", "lor": "∨",
       "wedge": "∧", "vee": "∨", "to": "→", "rightarrow": "→", "leftarrow": "←", "Rightarrow": "⇒",
       "Leftarrow": "⇐", "leftrightarrow": "↔", "Leftrightarrow": "⇔", "iff": "⇔", "mapsto": "↦", "infty": "∞",
       "partial": "∂", "nabla": "∇", "ldots": "…", "dots": "…", "cdots": "⋯", "vdots": "⋮", "ddots": "⋱",
       "mid": "∣", "parallel": "∥", "perp": "⊥", "oplus": "⊕", "otimes": "⊗", "odot": "⊙", "circ": "∘",
       "star": "⋆", "ast": "∗", "bullet": "∙", "langle": "⟨", "rangle": "⟩", "lfloor": "⌊", "rfloor": "⌋",
       "lceil": "⌈", "rceil": "⌉", "vert": "|", "Vert": "‖", "lVert": "‖", "rVert": "‖", "lvert": "|",
       "rvert": "|", "|": "‖", "{": "{", "}": "}", "%": "%", "#": "#", "&": "&", "_": "_", "$": "$",
       "prime": "′", "ell": "ℓ", "hbar": "ℏ", "Re": "ℜ", "Im": "ℑ", "triangleq": "≜", "colon": ":", "top": "⊤"}
NARY = {"sum": "∑", "prod": "∏", "int": "∫", "iint": "∬", "oint": "∮", "bigcup": "⋃", "bigcap": "⋂",
        "bigoplus": "⨁", "coprod": "∐"}
FUNCS = set("sin cos tan cot sec csc sinh cosh tanh arcsin arccos arctan log ln exp max min sup inf lim arg det dim "
            "ker gcd Pr argmax argmin".split())
LIMITS = {"max", "min", "sup", "inf", "lim", "argmax", "argmin"}
ACCENT = {"hat": "\u0302", "widehat": "\u0302", "bar": "\u0304", "overline": "\u0304", "tilde": "\u0303",
          "widetilde": "\u0303", "vec": "\u20d7", "dot": "\u0307", "ddot": "\u0308"}
MML_ACCENT = {"\u0302": "^", "\u0304": "¯", "\u0303": "~", "\u20d7": "→", "\u0307": "˙", "\u0308": "¨"}
SPACES = {",": "\u2009", ";": "\u2005", ":": "\u2005", " ": "\u00a0", "quad": "\u2003", "qquad": "\u2003\u2003",
          "!": ""}
IGNORE = {"displaystyle", "textstyle", "limits", "nolimits", "big", "Big", "bigl", "bigr", "Bigl", "Bigr", "bigg",
          "Bigg", "nonumber", "notag"}
ENVS = {"matrix": ("", ""), "pmatrix": ("(", ")"), "bmatrix": ("[", "]"), "vmatrix": ("|", "|"),
        "cases": ("{", ""), "aligned": ("", ""), "align": ("", ""), "split": ("", "")}
TOK = re.compile(r"\\[A-Za-z]+|\\.|\d+(?:\.\d+)?|\s+|.", re.S)
BB = {"C": "ℂ", "H": "ℍ", "N": "ℕ", "P": "ℙ", "Q": "ℚ", "R": "ℝ", "Z": "ℤ"}
CAL = {"B": "ℬ", "E": "ℰ", "F": "ℱ", "H": "ℋ", "I": "ℐ", "L": "ℒ", "M": "ℳ", "R": "ℛ"}


def _alpha(s, kind):
    table, base = (BB, 0x1D538) if kind == "bb" else (CAL, 0x1D49C)
    return "".join(table.get(c) or (chr(base + ord(c) - 65) if "A" <= c <= "Z" else "𝟙" if c == "1" else c) for c in s)


class _P:
    def __init__(self, src):
        self.src = src
        self.t = TOK.findall(src)
        self.i = 0

    def fail(self, msg):
        raise MathError("%s in math: %s" % (msg, self.src.strip()))

    def ws(self):
        while self.i < len(self.t) and self.t[self.i].isspace():
            self.i += 1

    def peek(self):
        self.ws()
        return self.t[self.i] if self.i < len(self.t) else None

    def next(self):
        k = self.peek()
        if k is None:
            self.fail("Unexpected end")
        self.i += 1
        return k

    def row(self, stop=()):
        out = []
        while True:
            k = self.peek()
            if k is None:
                if stop:
                    self.fail("Missing %s" % " or ".join(stop))
                return ("row", out)
            if k in stop:
                return ("row", out)
            node = self.scripted()
            if node is not None:
                out.append(node)

    def group(self):
        k = self.next()
        if k == "{":
            r = self.row(("}",))
            self.next()
            return r
        self.i -= 1
        node = self.atom()
        return node if node is not None else ("row", [])

    def raw(self):
        if self.next() != "{":
            self.fail("Expected {")
        depth, out = 1, []
        while self.i < len(self.t):
            k = self.t[self.i]
            self.i += 1
            depth += (k == "{") - (k == "}")
            if depth == 0:
                return re.sub(r"\\([%&_#$ ])", r"\1", re.sub(r"\\[,;:!]", "\u2009", "".join(out)))
            out.append(k)
        self.fail("Missing }")

    def scripted(self):
        base = self.atom()
        sub = sup = None
        while self.peek() in ("^", "_", "'"):
            k = self.next()
            if k == "'":
                sup = ("row", ([sup] if sup else []) + [("op", "′")])
            elif k == "^":
                g = self.group()
                sup = ("row", [sup, g]) if sup else g
            else:
                if sub:
                    self.fail("Double subscript")
                sub = self.group()
        if sub is None and sup is None:
            return base
        return ("script", base or ("row", []), sub, sup)

    def atom(self):
        k = self.next()
        if k == "{":
            r = self.row(("}",))
            self.next()
            return r
        if k == "}":
            self.fail("Unmatched }")
        if k in "^_":
            self.i -= 1
            return ("row", [])
        if not k.startswith("\\"):
            if k[0].isdigit():
                return ("num", k)
            if k.isalpha():
                return ("id", k, "i")
            if k == "&":
                self.fail("Unexpected &")
            return ("op", {"-": "−", "*": "∗"}.get(k, k))
        c = k[1:]
        if c in GREEK:
            return ("id", GREEK[c], "i")
        if c in GREEK_UP:
            return ("id", GREEK_UP[c], "p")
        if c in NARY:
            return ("nary", NARY[c])
        if c in FUNCS:
            return ("func", {"argmax": "arg max", "argmin": "arg min"}.get(c, c), c in LIMITS)
        if c in SPACES:
            return ("space", SPACES[c]) if SPACES[c] else None
        if c in IGNORE:
            return None
        if c in OPS:
            return ("op", OPS[c])
        if c in ("frac", "dfrac", "tfrac"):
            a = self.group()
            return ("frac", a, self.group())
        if c == "sqrt":
            idx = None
            if self.peek() == "[":
                self.next()
                idx = self.row(("]",))
                self.next()
            return ("sqrt", self.group(), idx)
        if c in ("text", "textrm", "mbox"):
            return ("text", self.raw())
        if c in ("mathrm", "operatorname", "textbf", "mathsf", "mathtt"):
            return ("func" if c == "operatorname" else "text", self.raw(), False)[: 3 if c == "operatorname" else 2]
        if c in ("mathbf", "boldsymbol", "bm"):
            return ("bold", self.group())
        if c == "mathit":
            return ("id", self.raw(), "i")
        if c in ("mathbb", "mathcal", "mathscr"):
            return ("id", _alpha(self.raw(), "bb" if c == "mathbb" else "cal"), "p")
        if c in ACCENT:
            return ("accent", ACCENT[c], self.group())
        if c == "left":
            l = self.delim()
            body = self.row(("\\right",))
            self.next()
            return ("delim", l, self.delim(), body)
        if c == "begin":
            env = self.raw().rstrip("*")
            if env not in ENVS:
                self.fail("Unsupported environment %s" % env)
            rows = [[]]
            while True:
                rows[-1].append(self.row(("&", "\\\\", "\\end")))
                k = self.next()
                if k == "\\\\":
                    rows.append([])
                elif k == "\\end":
                    self.raw()
                    break
            if rows and len(rows[-1]) == 1 and rows[-1][0] == ("row", []):
                rows.pop()
            grid = ("grid", rows, "lr"[env in ("aligned", "align", "split")] if env != "matrix" and "matrix" not in env else "c")
            l, r = ENVS[env]
            return ("delim", l, r, grid) if l or r else grid
        self.fail("Unsupported command %s" % k)

    def delim(self):
        k = self.next()
        if k == ".":
            return ""
        if k.startswith("\\"):
            if k[1:] not in OPS:
                self.fail("Unsupported delimiter %s" % k)
            return OPS[k[1:]]
        return k


def parse(src):
    return _P(src).row()


# ---------- MathML ----------
def _mml(n, bold=False):
    k = n[0]
    if k == "row":
        return "<mrow>%s</mrow>" % "".join(_mml(x, bold) for x in n[1])
    if k == "id":
        v = ' mathvariant="normal"' if n[2] == "p" or bold else ""
        s = ' style="font-weight:bold"' if bold else ""
        return "<mi%s%s>%s</mi>" % (v, s, escape(n[1]))
    if k == "num":
        return "<mn>%s</mn>" % n[1]
    if k == "op":
        fence = ' stretchy="false"' if n[1] in "()[]{}|‖⟨⟩⌊⌋⌈⌉" else ""
        return "<mo%s>%s</mo>" % (fence, escape(n[1]))
    if k == "nary":
        return "<mo>%s</mo>" % n[1]
    if k == "func":
        return '<mi mathvariant="normal">%s</mi><mspace width="0.17em"/>' % escape(n[1])
    if k == "text":
        return "<mtext>%s</mtext>" % escape(n[1]).replace(" ", "\u00a0")
    if k == "space":
        return "<mtext>%s</mtext>" % n[1]
    if k == "frac":
        return "<mfrac>%s%s</mfrac>" % (_mml(n[1], bold), _mml(n[2], bold))
    if k == "sqrt":
        return "<mroot>%s%s</mroot>" % (_mml(n[1]), _mml(n[2])) if n[2] else "<msqrt>%s</msqrt>" % _mml(n[1])
    if k == "bold":
        return _mml(n[1], True)
    if k == "accent":
        return '<mover accent="true">%s<mo stretchy="false">%s</mo></mover>' % (_mml(n[2], bold), MML_ACCENT[n[1]])
    if k == "delim":
        f = lambda c: '<mo stretchy="true" fence="true">%s</mo>' % escape(c) if c else ""
        return "<mrow>%s%s%s</mrow>" % (f(n[1]), _mml(n[3], bold), f(n[2]))
    if k == "grid":
        al = {"c": "center", "l": "left", "r": "right left"}[n[2]]
        return '<mtable columnalign="%s">%s</mtable>' % (al, "".join(
            "<mtr>%s</mtr>" % "".join('<mtd style="text-align:%s">%s</mtd>' % (
                al if n[2] != "r" else ("right" if j % 2 == 0 else "left"), _mml(c)) for j, c in enumerate(r)) for r in n[1]))
    if k == "script":
        _, base, sub, sup = n
        under = (base[0] == "nary" and base[1] not in "∫∬∮") or (base[0] == "func" and base[2])
        b = _mml(base, bold)
        if base[0] == "func":
            b = '<mi mathvariant="normal">%s</mi>' % escape(base[1])
        a, c, d = ("munder", "mover", "munderover") if under else ("msub", "msup", "msubsup")
        if sub is not None and sup is not None:
            r = "<%s>%s%s%s</%s>" % (d, b, _mml(sub), _mml(sup), d)
        elif sub is not None:
            r = "<%s>%s%s</%s>" % (a, b, _mml(sub), a)
        else:
            r = "<%s>%s%s</%s>" % (c, b, _mml(sup), c)
        return r + ('<mspace width="0.17em"/>' if base[0] == "func" else "")
    raise MathError(k)


def to_mathml(src, display=False):
    return '<math xmlns="http://www.w3.org/1998/Math/MathML"%s>%s</math>' % (
        ' display="block"' if display else "", _mml(parse(src)))


# ---------- OMML ----------
def _r(text, sty):
    return ('<m:r><m:rPr><m:sty m:val="%s"/></m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>'
            '</w:rPr><m:t xml:space="preserve">%s</m:t></m:r>' % (sty, escape(text, False)))


def _nary(op, sub, sup, body):
    loc = "subSup" if op in "∫∬∮" else "undOvr"
    return ('<m:nary><m:naryPr><m:chr m:val="%s"/><m:limLoc m:val="%s"/>%s%s</m:naryPr><m:sub>%s</m:sub>'
            '<m:sup>%s</m:sup><m:e>%s</m:e></m:nary>' % (
                op, loc, "" if sub else '<m:subHide m:val="1"/>', "" if sup else '<m:supHide m:val="1"/>',
                _om(sub) if sub else "", _om(sup) if sup else "", body))


def _om(n, bold=False):
    k = n[0]
    if k == "row":
        out, items, i = [], n[1], 0
        while i < len(items):
            x = items[i]
            core = x if x[0] == "nary" else x[1] if x[0] == "script" and x[1][0] == "nary" else None
            if core:
                # Word needs the operand inside the operator, so take the following atom.
                body = _om(("row", items[i + 1:i + 2]), bold)
                if i + 1 < len(items):
                    nx = items[i + 1]
                    if nx[0] == "nary" or (nx[0] == "script" and nx[1][0] == "nary"):
                        body = _om(("row", items[i + 1:]), bold)
                        i = len(items)
                out.append(_nary(core[1], x[2] if x[0] == "script" else None, x[3] if x[0] == "script" else None, body))
                i += 2
                continue
            out.append(_om(x, bold))
            i += 1
        return "".join(out)
    if k == "id":
        return _r(n[1], "b" if bold else n[2])
    if k == "num":
        return _r(n[1], "b" if bold else "p")
    if k in ("op", "text", "space"):
        return _r(n[1], "p")
    if k == "nary":
        return _nary(n[1], None, None, "")
    if k == "func":
        return _r(n[1] + "\u2009", "p")
    if k == "bold":
        return _om(n[1], True)
    if k == "frac":
        return "<m:f><m:num>%s</m:num><m:den>%s</m:den></m:f>" % (_om(n[1], bold), _om(n[2], bold))
    if k == "sqrt":
        pr = "" if n[2] else '<m:radPr><m:degHide m:val="1"/></m:radPr>'
        return "<m:rad>%s<m:deg>%s</m:deg><m:e>%s</m:e></m:rad>" % (pr, _om(n[2]) if n[2] else "", _om(n[1]))
    if k == "accent":
        return '<m:acc><m:accPr><m:chr m:val="%s"/></m:accPr><m:e>%s</m:e></m:acc>' % (n[1], _om(n[2], bold))
    if k == "delim":
        return '<m:d><m:dPr><m:begChr m:val="%s"/><m:endChr m:val="%s"/></m:dPr><m:e>%s</m:e></m:d>' % (
            escape(n[1]), escape(n[2]), _om(n[3], bold))
    if k == "grid":
        cols = max(len(r) for r in n[1])
        jc = {"c": "center", "l": "left", "r": "right"}[n[2]]
        pr = ('<m:mPr><m:mcs><m:mc><m:mcPr><m:count m:val="%d"/><m:mcJc m:val="%s"/></m:mcPr></m:mc></m:mcs></m:mPr>'
              % (cols, jc))
        rows = "".join("<m:mr>%s</m:mr>" % "".join("<m:e>%s</m:e>" % _om(c) for c in r + [("row", [])] * (cols - len(r)))
                       for r in n[1])
        return "<m:m>%s%s</m:m>" % (pr, rows)
    if k == "script":
        _, base, sub, sup = n
        if base[0] == "nary":
            return _nary(base[1], sub, sup, "")
        if base[0] == "func" and base[2] and sub is not None and sup is None:
            return "<m:limLow><m:e>%s</m:e><m:lim>%s</m:lim></m:limLow>" % (_r(base[1], "p"), _om(sub))
        b = _r(base[1], "p") if base[0] == "func" else _om(base, bold)
        if sub is not None and sup is not None:
            return "<m:sSubSup><m:e>%s</m:e><m:sub>%s</m:sub><m:sup>%s</m:sup></m:sSubSup>" % (b, _om(sub), _om(sup))
        if sub is not None:
            return "<m:sSub><m:e>%s</m:e><m:sub>%s</m:sub></m:sSub>" % (b, _om(sub))
        return "<m:sSup><m:e>%s</m:e><m:sup>%s</m:sup></m:sSup>" % (b, _om(sup))
    raise MathError(k)


def to_omml(src):
    return "<m:oMath>%s</m:oMath>" % _om(parse(src))
