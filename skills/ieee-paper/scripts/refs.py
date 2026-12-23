#!/usr/bin/env python3
"""Find, add and verify references using OpenAlex, Crossref and arXiv.

  refs.py search "query" [--limit 8] [--since 2020]
  refs.py add name2024word=DOI other2023=arXiv:2301.00001 paper2017=https://... --refs refs.json
      (a URL works when the publisher's page carries citation metadata: NeurIPS, PMLR, ACL, ...)
  refs.py add-web --key k --title T --org O --url U [--year Y] --refs refs.json
  refs.py verify --refs refs.json
"""
import argparse
import datetime
import difflib
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

UA = "ieee-paper-skill/1.0"


def get(url, tries=3, raw=False):
    for n in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = r.read()
            return d if raw else json.loads(d)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code not in (429, 500, 502, 503) or n == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if n == tries - 1:
                raise
        time.sleep(2 * (n + 1))


def clean(s):
    s = html.unescape(html.unescape(re.sub(r"<[^>]+>", "", s or "")))
    return re.sub(r"\s+", " ", s).strip()


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", clean(s).lower()).strip()


def crossref(doi):
    d = get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
    if not d:
        return None
    m = d["message"]
    first = lambda k: clean((m.get(k) or [""])[0])
    title = first("title")
    if first("subtitle") and norm(first("subtitle")) not in norm(title):
        title += ": " + first("subtitle")
    parts = None
    for k in ("published-print", "issued", "published-online", "published"):
        parts = (m.get(k) or {}).get("date-parts")
        if parts and parts[0] and parts[0][0]:
            break
    t = {"proceedings-article": "conference", "book": "book", "monograph": "book", "edited-book": "book",
         "book-chapter": "conference", "posted-content": "preprint", "dataset": "dataset"}.get(m.get("type"), "article")
    return {"type": t, "title": title,
            "authors": [{"given": a.get("given", ""), "family": a.get("family") or a.get("name", "")}
                        for a in m.get("author", [])],
            "year": parts[0][0] if parts and parts[0] else "",
            "venue": first("container-title") or clean((m.get("institution") or [{}])[0].get("name", "")),
            "volume": m.get("volume", ""), "issue": m.get("issue", ""), "pages": m.get("page", ""),
            "publisher": m.get("publisher", ""), "doi": m.get("DOI", doi), "abstract": clean(m.get("abstract", ""))}


def arxiv_entries(params):
    d = get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode(params), raw=True)
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    out = []
    for e in ET.fromstring(d).findall("a:entry", ns):
        link = e.findtext("a:id", "", ns)
        if "/abs/" not in link:
            continue
        au = []
        for a in e.findall("a:author", ns):
            p = a.findtext("a:name", "", ns).split()
            if p:
                au.append({"given": " ".join(p[:-1]), "family": p[-1]})
        out.append({"type": "preprint", "title": clean(e.findtext("a:title", "", ns)), "authors": au,
                    "year": int(e.findtext("a:published", "0000", ns)[:4]), "venue": "arXiv",
                    "arxiv": re.sub(r"v\d+$", "", link.split("/abs/")[1]),
                    "published_doi": e.findtext("x:doi", "", ns), "abstract": clean(e.findtext("a:summary", "", ns))})
    return out


def arxiv_id(s):
    s = re.sub(r"(?i)^(https?://)?(dx\.)?(doi\.org/)?(10\.48550/arxiv\.|arxiv:|(www\.)?arxiv\.org/(abs|pdf)/)", "", s.strip())
    m = re.match(r"(\d{4}\.\d{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/\d{7})(v\d+)?(\.pdf)?$", s)
    return m.group(1) if m else None


def page_meta(url):
    """Read the citation_* tags that publishers put in their pages."""
    d = get(url, raw=True)
    if not d:
        return None
    tags = {}
    for t in re.findall(r"<meta\b[^>]*>", d.decode("utf-8", "replace"), re.I):
        n = re.search(r"""name\s*=\s*["']?(citation_\w+)""", t, re.I)
        c = re.search(r"""content\s*=\s*(?:"([^"]*)"|'([^']*)')""", t, re.I)
        if n and c:
            tags.setdefault(n.group(1).lower(), []).append(clean(c.group(1) or c.group(2)))
    g = lambda k: (tags.get("citation_" + k) or [""])[0]
    if not g("title") or not tags.get("citation_author"):
        return None
    au = []
    for a in tags["citation_author"]:
        if "," in a:
            f, v = a.split(",", 1)
        else:
            v, _, f = a.rpartition(" ")
        au.append({"given": v.strip(), "family": f.strip()})
    y = re.search(r"\d{4}", g("publication_date") or g("date") or g("year"))
    conf = g("conference_title") or g("inbook_title")
    venue = conf or g("journal_title")
    # NeurIPS files its proceedings under a journal tag.
    is_conf = bool(conf) or bool(re.search(r"advances in neural|proceedings|conference", venue, re.I))
    return {"type": "conference" if is_conf else "article", "title": g("title"), "authors": au,
            "year": int(y.group(0)) if y else "", "venue": venue, "volume": g("volume"), "issue": g("issue"),
            "pages": "-".join(x for x in (g("firstpage"), g("lastpage")) if x), "publisher": g("publisher"),
            "doi": g("doi"), "url": url, "abstract": g("abstract")}


def fetch(ident):
    a = arxiv_id(ident)
    if a:
        e = arxiv_entries({"id_list": a})
        return e[0] if e else None
    if re.match(r"https?://", ident.strip()) and "doi.org/" not in ident:
        return page_meta(ident.strip())
    return crossref(re.sub(r"(?i)^(https?://)?(dx\.)?doi\.org/|^doi:\s*", "", ident.strip()))


def openalex_info(doi):
    try:
        return get("https://api.openalex.org/works/doi:%s?select=is_retracted,abstract_inverted_index"
                   % urllib.parse.quote(doi, safe="/")) or {}
    except Exception:
        return {}


def abstract_of(w):
    idx = w.get("abstract_inverted_index") or {}
    return clean(" ".join(x for _, x in sorted((p, k) for k, ps in idx.items() for p in ps)))


def search(q, limit, since):
    found, seen = [], set()

    def add(r):
        k = norm(r["title"])
        if k and k not in seen:
            seen.add(k)
            found.append(r)
    errors = []
    try:
        p = {"search": q, "per-page": limit,
             "select": "display_name,publication_year,doi,cited_by_count,is_retracted,authorships,primary_location,abstract_inverted_index"}
        if since:
            p["filter"] = "from_publication_date:%d-01-01" % since
        for w in get("https://api.openalex.org/works?" + urllib.parse.urlencode(p))["results"]:
            if w.get("is_retracted") or not w.get("doi"):
                continue
            src = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
            au = [a["author"]["display_name"] for a in w.get("authorships", [])[:3]]
            add({"title": clean(w["display_name"]), "year": w["publication_year"], "who": ", ".join(au), "venue": src,
                 "id": w["doi"].replace("https://doi.org/", ""), "cited": w["cited_by_count"], "abstract": abstract_of(w)})
    except Exception as e:
        errors.append("OpenAlex: %s" % e)
    try:
        for e in arxiv_entries({"search_query": " AND ".join("all:" + w for w in re.findall(r"[\w\-]+", q)),
                                "max_results": max(3, limit // 2), "sortBy": "relevance"}):
            if since and e["year"] < since:
                continue
            add({"title": e["title"], "year": e["year"], "who": ", ".join(a["family"] for a in e["authors"][:3]),
                 "venue": "arXiv", "id": e["published_doi"] or "arXiv:" + e["arxiv"], "cited": None, "abstract": e["abstract"]})
    except Exception as e:
        errors.append("arXiv: %s" % e)
    if len(found) < 3:
        try:
            p = {"query.bibliographic": q, "rows": limit}
            if since:
                p["filter"] = "from-pub-date:%d" % since
            for m in get("https://api.crossref.org/works?" + urllib.parse.urlencode(p))["message"]["items"]:
                if m.get("title"):
                    add({"title": clean(m["title"][0]), "year": (m.get("issued", {}).get("date-parts") or [[""]])[0][0],
                         "who": ", ".join(a.get("family", "") for a in m.get("author", [])[:3]),
                         "venue": clean((m.get("container-title") or [""])[0]), "id": m["DOI"],
                         "cited": m.get("is-referenced-by-count"), "abstract": clean(m.get("abstract", ""))})
        except Exception as e:
            errors.append("Crossref: %s" % e)
    for r in found:
        print("- %s (%s)\n  %s | %s | cited %s\n  ID: %s\n  %s" % (
            r["title"], r["year"], r["who"], r["venue"] or "venue unknown", "?" if r["cited"] is None else r["cited"],
            r["id"], (r["abstract"][:600] + ("..." if len(r["abstract"]) > 600 else "")) or "(no abstract available)"))
    for e in errors:
        print("Source unavailable. " + e, file=sys.stderr)
    return 0 if found else 1


def load(p):
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save(p, d):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def verify_one(k, r):
    ident = r.get("doi") or (r.get("arxiv") and "arXiv:" + r["arxiv"]) or r.get("url")
    if not ident:
        return "FAIL", "%s: no DOI, arXiv ID or URL, so it cannot be verified" % k
    try:
        if r.get("type") == "web":
            get(ident, raw=True)
            return "WARN", "%s: web source, the page opens; confirm the details by eye" % k
        real = fetch(ident)
    except Exception as e:
        return "WARN", "%s: lookup failed (%s); try again" % (k, e)
    if not real:
        return "FAIL", "%s: %s does not exist or has no citation data" % (k, ident)
    fam = lambda x: norm(x["authors"][0]["family"]) if x.get("authors") else ""
    if difflib.SequenceMatcher(None, norm(r["title"]), norm(real["title"])).ratio() < 0.85:
        return "FAIL", "%s: title does not match %s (real title: %s)" % (k, ident, real["title"])
    if fam(r) != fam(real):
        return "FAIL", "%s: first author does not match %s" % (k, ident)
    if str(r.get("year")) != str(real["year"]):
        return "FAIL", "%s: year is %s, source says %s" % (k, r.get("year"), real["year"])
    if r.get("doi") and openalex_info(r["doi"]).get("is_retracted"):
        return "FAIL", "%s: this paper has been retracted" % k
    return "PASS", "%s: verified" % k


def verify(refs):
    """Looks every entry up again. Returns [(level, message)] in the order given."""
    out = {}
    with ThreadPoolExecutor(4) as ex:
        jobs = {k: ex.submit(verify_one, k, r) for k, r in refs.items() if r.get("doi") or not r.get("arxiv")}
        for k, r in refs.items():  # arXiv asks for one request at a time, 3 s apart
            if k not in jobs:
                out[k] = verify_one(k, r)
                time.sleep(3)
        out.update({k: j.result() for k, j in jobs.items()})
    return [out[k] for k in refs]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=8)
    s.add_argument("--since", type=int)
    s = sp.add_parser("add")
    s.add_argument("items", nargs="+", metavar="key=ID")
    s.add_argument("--refs", required=True)
    s = sp.add_parser("add-web")
    for a in ("key", "title", "org", "url", "refs"):
        s.add_argument("--" + a, required=True)
    s.add_argument("--year", default="")
    s = sp.add_parser("verify")
    s.add_argument("--refs", required=True)
    a = ap.parse_args()
    if a.cmd == "search":
        return search(a.query, a.limit, a.since)
    if a.cmd == "add":
        d, bad = load(a.refs), 0

        def look(ident):
            r = fetch(ident)
            return r, openalex_info(r["doi"]) if r and r.get("doi") else {}
        pool = ThreadPoolExecutor(4)
        jobs = {i: pool.submit(look, i.partition("=")[2]) for i in a.items if not arxiv_id(i.partition("=")[2])}
        for item in a.items:
            key, eq, ident = item.partition("=")
            if not eq or not re.match(r"[\w:.\-]+$", key):
                sys.exit("Write each item as key=ID, for example smith2024model=10.1000/xyz")
            try:
                r, info = jobs[item].result() if item in jobs else look(ident)
            except Exception as e:
                r, info = None, {}
                print("%s: lookup failed: %s" % (ident, e), file=sys.stderr)
            if not r or info.get("is_retracted"):
                print("NOT ADDED %s: %s. Do not cite it." % (key, "retracted" if r else "not found"), file=sys.stderr)
                bad += 1
                continue
            r["abstract"] = r["abstract"] or abstract_of(info)
            d[key] = r
            save(a.refs, d)
            gaps = [f for f in ("authors", "year", "venue", "title") if not r.get(f)]
            print("Added %s: %s (%s, %s)%s" % (key, r["title"], r["venue"], r["year"], " | MISSING: " + ", ".join(gaps) if gaps else ""))
            if arxiv_id(ident):
                time.sleep(3)
        return 1 if bad else 0
    if a.cmd == "add-web":
        d = load(a.refs)
        d[a.key] = {"type": "web", "title": a.title, "authors": [], "venue": a.org, "year": a.year, "url": a.url,
                    "accessed": datetime.date.today().strftime("%b. %d, %Y").replace("May.", "May")}
        save(a.refs, d)
        print("Added %s (web source)" % a.key)
        return 0
    res = verify(load(a.refs))
    for l, m in res:
        print("%s  %s" % (l, m))
    return 1 if any(l == "FAIL" for l, _ in res) else 0


if __name__ == "__main__":
    sys.exit(main())
