import shutil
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


# ---------------------------------------------------------------- OpenAlex with page paging
OUT = "openalex_fix_out"
os.makedirs(OUT, exist_ok=True)
url = "https://api.openalex.org/works"
flt = f"title_and_abstract.search:{q_openalex()},from_publication_date:{FROM_YEAR}-01-01"
log = {"date_utc": datetime.datetime.utcnow().isoformat(timespec="seconds"), "query": q_openalex(),
       "pages": []}
works, total, page = [], None, 1
while True:
    params = {"filter": flt, "per-page": 200, "page": page}
    if OPENALEX_KEY: params["api_key"] = OPENALEX_KEY
    r = None
    for k in range(6):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=90)
        except requests.RequestException as e:
            print(f"page {page}: network error {e}"); time.sleep(5*(k+1)); continue
        print(f"page {page}: HTTP {r.status_code}")
        if r.status_code == 200: break
        print("   ", r.text[:400]); time.sleep(5*(k+1))
    log["pages"].append({"page": page, "status": None if r is None else r.status_code})
    if r is None or r.status_code != 200: break
    js = r.json()
    total = js.get("meta", {}).get("count", total)
    res = js.get("results", [])
    works += res
    print(f"   got {len(res)}, total so far {len(works)} of {total}")
    if not res or len(works) >= total: break
    page += 1; time.sleep(1)
log["reported_total"], log["retrieved"] = total, len(works)
rows = []
for w in works:
    loc = (w.get("primary_location") or {}); src = (loc.get("source") or {})
    rows.append({"source": "openalex", "source_id": w.get("id", ""), "title": w.get("title") or "",
        "year": w.get("publication_year"), "doi": norm_doi(w.get("doi")), "arxiv": "",
        "venue": src.get("display_name") or "", "type": w.get("type") or "",
        "authors": "; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:20]),
        "abstract": abstract_from_inverted(w.get("abstract_inverted_index")),
        "language": w.get("language") or "", "cited_by": w.get("cited_by_count"),
        "url": loc.get("landing_page_url") or ""})
pd.DataFrame(rows).to_csv(f"{OUT}/openalex_records.csv", index=False, encoding="utf-8-sig")
with open(f"{OUT}/raw_openalex.jsonl", "w", encoding="utf-8") as f:
    for w in works: f.write(json.dumps(w, ensure_ascii=False) + "\n")
with open(f"{OUT}/openalex_log.json", "w") as f: json.dump(log, f, indent=2)
print(f"\nDone: {len(works)} of {total} records.")
shutil.make_archive(OUT, "zip", OUT)
try:
    from google.colab import files; files.download(OUT + ".zip")
except ImportError:
    print("zip:", OUT + ".zip")
