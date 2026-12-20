"""
Article 2 (systematic scoping review) — reproducible literature search.

Queries OpenAlex, Semantic Scholar and arXiv with FIXED query strings (protocol §5),
saves raw responses, merges and deduplicates records, and checks recall on a set
of known seed papers.

Run in Google Colab (or any machine with internet):
    !pip install requests pandas
    !python review_search.py            # or paste into a cell and run main()

Outputs (folder review_search_out/):
    raw_openalex.jsonl, raw_s2.jsonl, raw_arxiv.jsonl   raw records as returned
    records_all.csv                                     deduplicated, with screening columns
    search_log.json                                     date, queries, hit counts, seed recall
Send the whole folder (zip) back for screening.
"""
import json, re, time, datetime, os, sys, unicodedata
import xml.etree.ElementTree as ET
import requests
import pandas as pd

OUT = "review_search_out"
FROM_YEAR = 2017
UA = {"User-Agent": "PhD-review-search/1.0 (SPbGUPTD; academic use)"}
OPENALEX_KEY = os.environ.get("OPENALEX_API_KEY", "")      # optional
S2_KEY = os.environ.get("S2_API_KEY", "")                   # optional, raises rate limit

# ---------------------------------------------------------------- queries (protocol §5.1)
A_TERMS = ['"physics-informed neural network"', '"physics-informed neural networks"',
           '"physics informed neural network"', '"physics informed neural networks"',
           'PINN', 'PINNs']
B_TERMS = ['"hyperparameter optimization"', '"hyperparameter optimisation"',
           '"hyper-parameter"', 'hyperparameter', 'hyperparameters',
           '"neural architecture search"', '"architecture search"', 'AutoML',
           '"genetic algorithm"', 'evolutionary', 'neuroevolution',
           '"differential evolution"', '"particle swarm"', '"CMA-ES"',
           '"Bayesian optimization"', '"Bayesian optimisation"', '"random search"',
           'Hyperband', 'Optuna', '"tree-structured Parzen"']

def q_openalex():
    return f"({' OR '.join(A_TERMS)}) AND ({' OR '.join(B_TERMS)})"

def q_s2():
    # S2 bulk syntax: | = OR, + = AND, "..." = phrase
    a = " | ".join(t for t in A_TERMS)
    b = " | ".join(t for t in B_TERMS)
    return f"({a}) + ({b})"

def q_arxiv():
    def f(t):
        t = t.replace('-', ' ') if t.startswith('"') else t
        return f"abs:{t}"
    a = " OR ".join(dict.fromkeys(f(t) for t in A_TERMS))
    b = " OR ".join(dict.fromkeys(f(t) for t in B_TERMS))
    return f"({a}) AND ({b})"

# Known relevant papers: the search must find them (validation of the query).
SEEDS = {
    "Kaplarevic-Malisic 2023 (ASOC)": {"doi": "10.1016/j.asoc.2023.110646"},
    "Buzaev 2024 (Doklady Math)":     {"doi": "10.1134/s1064562424602300"},
    "Auto-PINN":                       {"arxiv": "2205.13748"},
    "Escapil-Inchauspe & Ruz (Helmholtz HPO)": {"arxiv": "2205.06704"},
    "NAS-PINN":                        {"arxiv": "2305.10127"},
    "Buzaev 2026 two-stage evol. HPO": {"arxiv": "2606.20442"},
}

# ---------------------------------------------------------------- helpers
def get(url, params=None, headers=None, tries=6):
    for k in range(tries):
        try:
            r = requests.get(url, params=params, headers={**UA, **(headers or {})}, timeout=60)
            if r.status_code == 200:
                return r
            if r.status_code in (429, 500, 502, 503, 504):
                wait = 5 * (k + 1)
                print(f"  HTTP {r.status_code}, retry in {wait}s"); time.sleep(wait); continue
            print(f"  HTTP {r.status_code}: {r.text[:300]}"); return None
        except requests.RequestException as e:
            print(f"  network error {e}, retry"); time.sleep(5 * (k + 1))
    return None

def norm_title(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", t).strip()

def norm_doi(d):
    if not d: return ""
    d = d.lower().strip()
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d)

def abstract_from_inverted(inv):
    if not inv: return ""
    pos = {}
    for w, idx in inv.items():
        for i in idx: pos[i] = w
    return " ".join(pos[i] for i in sorted(pos))

# ---------------------------------------------------------------- sources
def search_openalex(query):
    url = "https://api.openalex.org/works"
    params = {"filter": f"title_and_abstract.search:{query},from_publication_date:{FROM_YEAR}-01-01",
              "per-page": 200, "cursor": "*"}
    if OPENALEX_KEY: params["api_key"] = OPENALEX_KEY
    recs, total = [], None
    while True:
        r = get(url, params)
        if r is None: break
        js = r.json()
        total = js.get("meta", {}).get("count", total)
        for w in js.get("results", []):
            loc = (w.get("primary_location") or {})
            src = (loc.get("source") or {})
            ids = w.get("ids") or {}
            recs.append({
                "source": "openalex", "source_id": w.get("id", ""),
                "title": w.get("title") or "", "year": w.get("publication_year"),
                "doi": norm_doi(w.get("doi")), "arxiv": "",
                "venue": src.get("display_name") or "", "type": w.get("type") or "",
                "authors": "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:20]),
                "abstract": abstract_from_inverted(w.get("abstract_inverted_index")),
                "language": w.get("language") or "", "cited_by": w.get("cited_by_count"),
                "url": loc.get("landing_page_url") or ids.get("doi") or "",
                "_raw": w})
        nxt = js.get("meta", {}).get("next_cursor")
        if not nxt or not js.get("results"): break
        params["cursor"] = nxt; time.sleep(0.2)
    print(f"OpenAlex: reported {total}, retrieved {len(recs)}")
    return recs, total

def search_s2(query):
    url = "https://api.semanticscholar.org/graph/v1/paper/search/bulk"
    fields = "title,abstract,year,externalIds,venue,publicationTypes,authors,citationCount,url"
    params = {"query": query, "fields": fields, "year": f"{FROM_YEAR}-"}
    headers = {"x-api-key": S2_KEY} if S2_KEY else {}
    recs, total = [], None
    while True:
        r = get(url, params, headers)
        if r is None: break
        js = r.json()
        total = js.get("total", total)
        for p in js.get("data", []):
            ext = p.get("externalIds") or {}
            recs.append({
                "source": "s2", "source_id": p.get("paperId", ""),
                "title": p.get("title") or "", "year": p.get("year"),
                "doi": norm_doi(ext.get("DOI")), "arxiv": ext.get("ArXiv") or "",
                "venue": p.get("venue") or "", "type": ",".join(p.get("publicationTypes") or []),
                "authors": "; ".join(a.get("name", "") for a in (p.get("authors") or [])[:20]),
                "abstract": p.get("abstract") or "", "language": "",
                "cited_by": p.get("citationCount"), "url": p.get("url") or "", "_raw": p})
        tok = js.get("token")
        if not tok: break
        params["token"] = tok; time.sleep(1.1)
    print(f"Semantic Scholar: reported {total}, retrieved {len(recs)}")
    return recs, total

def search_arxiv(query):
    url = "https://export.arxiv.org/api/query"
    ns = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/",
          "x": "http://arxiv.org/schemas/atom"}
    recs, start, total, step = [], 0, None, 200
    while True:
        r = get(url, {"search_query": query, "start": start, "max_results": step,
                      "sortBy": "submittedDate", "sortOrder": "descending"})
        if r is None: break
        root = ET.fromstring(r.content)
        total = int(root.findtext("o:totalResults", default="0", namespaces=ns))
        entries = root.findall("a:entry", ns)
        stop = False
        for e in entries:
            pub = e.findtext("a:published", default="", namespaces=ns)
            year = int(pub[:4]) if pub[:4].isdigit() else None
            if year and year < FROM_YEAR: stop = True; continue
            aid = e.findtext("a:id", default="", namespaces=ns).rsplit("/abs/", 1)[-1]
            aid = re.sub(r"v\d+$", "", aid)
            doi = e.findtext("x:doi", default="", namespaces=ns)
            recs.append({
                "source": "arxiv", "source_id": aid,
                "title": " ".join(e.findtext("a:title", default="", namespaces=ns).split()),
                "year": year, "doi": norm_doi(doi), "arxiv": aid,
                "venue": e.findtext("x:journal_ref", default="", namespaces=ns) or "arXiv",
                "type": "preprint",
                "authors": "; ".join(a.findtext("a:name", default="", namespaces=ns)
                                     for a in e.findall("a:author", ns)[:20]),
                "abstract": " ".join(e.findtext("a:summary", default="", namespaces=ns).split()),
                "language": "en", "cited_by": None, "url": f"https://arxiv.org/abs/{aid}",
                "_raw": {"id": aid, "published": pub}})
        start += step
        if stop or not entries or start >= total: break
        time.sleep(3.1)  # arXiv API etiquette
    print(f"arXiv: reported {total}, retrieved {len(recs)}")
    return recs, total

# ---------------------------------------------------------------- merge
def merge(all_recs):
    df = pd.DataFrame([{k: v for k, v in r.items() if k != "_raw"} for r in all_recs])
    df["ntitle"] = df["title"].map(norm_title)
    # arXiv id from DOI 10.48550/arxiv.XXXX
    m = df["doi"].str.extract(r"10\.48550/arxiv\.(.+)$", expand=False)
    df.loc[m.notna() & (df["arxiv"] == ""), "arxiv"] = m
    # group key: arXiv id > DOI > normalised title (union-find over the three keys)
    parent = list(range(len(df)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for col in ["arxiv", "doi", "ntitle"]:
        first = {}
        for i, v in enumerate(df[col]):
            if not v or (col == "ntitle" and len(v) < 20): continue
            if v in first: parent[find(i)] = find(first[v])
            else: first[v] = i
    df["group"] = [find(i) for i in range(len(df))]
    pref = {"openalex": 0, "s2": 1, "arxiv": 2}
    rows = []
    for g, sub in df.groupby("group"):
        sub = sub.assign(_p=sub["source"].map(pref)).sort_values("_p")
        best = sub.iloc[0].to_dict()
        for col in ["doi", "arxiv", "abstract", "venue", "authors"]:
            if not best[col]:
                vals = [v for v in sub[col] if v]
                if vals: best[col] = max(vals, key=len) if col == "abstract" else vals[0]
        best["sources"] = ",".join(sorted(set(sub["source"])))
        best["all_dois"] = ",".join(sorted(set(v for v in sub["doi"] if v)))
        rows.append(best)
    out = pd.DataFrame(rows).drop(columns=["group", "_p", "source", "source_id"], errors="ignore")
    out = out.sort_values(["year", "ntitle"], ascending=[False, True]).reset_index(drop=True)
    out.insert(0, "rec_id", [f"R{i+1:04d}" for i in range(len(out))])
    for c in ["ta_decision", "ta_reason", "ta_note", "ft_decision", "ft_reason"]:
        out[c] = ""
    return out

def seed_recall(df):
    res = {}
    for name, key in SEEDS.items():
        if "doi" in key:
            hit = df["all_dois"].str.contains(key["doi"], regex=False).any() or (df["doi"] == key["doi"]).any()
        else:
            hit = (df["arxiv"] == key["arxiv"]).any()
        res[name] = bool(hit)
    return res

def main():
    os.makedirs(OUT, exist_ok=True)
    log = {"date_utc": datetime.datetime.utcnow().isoformat(timespec="seconds"),
           "from_year": FROM_YEAR, "python": sys.version.split()[0],
           "pandas": pd.__version__, "requests": requests.__version__, "sources": {}}
    all_recs = []
    for name, fn, q in [("openalex", search_openalex, q_openalex()),
                        ("s2", search_s2, q_s2()),
                        ("arxiv", search_arxiv, q_arxiv())]:
        print(f"\n== {name}\nquery: {q}")
        recs, total = fn(q)
        with open(f"{OUT}/raw_{name}.jsonl", "w", encoding="utf-8") as f:
            for r in recs: f.write(json.dumps(r["_raw"], ensure_ascii=False) + "\n")
        log["sources"][name] = {"query": q, "reported_total": total, "retrieved": len(recs)}
        all_recs += recs
    df = merge(all_recs)
    df.drop(columns=["ntitle"]).to_csv(f"{OUT}/records_all.csv", index=False, encoding="utf-8-sig")
    log["records_before_dedup"] = len(all_recs)
    log["records_after_dedup"] = len(df)
    log["seed_recall"] = seed_recall(df)
    with open(f"{OUT}/search_log.json", "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)
    print("\n== summary")
    print(json.dumps({k: v for k, v in log.items() if k != "sources"}, indent=2, ensure_ascii=False))
    missing = [k for k, v in log["seed_recall"].items() if not v]
    if missing:
        print("\nWARNING: seed papers not found:", missing, "-> send this output to Claude")
    print(f"\nDone. Zip and send the folder '{OUT}'.")

if __name__ == "__main__":
    main()
