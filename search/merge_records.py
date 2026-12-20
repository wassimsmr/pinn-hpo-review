# Usage: python merge_records.py <dir_with_review_search.py> records_all.csv openalex_records.csv records_merged.csv
import sys, pandas as pd
sys.path.insert(0, sys.argv[1])
import review_search as s
prev = pd.read_csv(sys.argv[2], dtype=str).fillna("")
oa = pd.read_csv(sys.argv[3], dtype=str).fillna("")
recs = []
for _, r in oa.iterrows():
    d = r.to_dict(); d["source"] = "openalex"; recs.append(d)
for _, r in prev.iterrows():
    d = {k: r[k] for k in ["title","year","doi","arxiv","venue","type","authors","abstract","language","cited_by","url"]}
    d["source"] = "prev"; d["source_id"] = r["rec_id"]; d["_prevsrc"] = r["sources"]; recs.append(d)
df = pd.DataFrame(recs)
df["ntitle"] = df["title"].map(s.norm_title)
parent = list(range(len(df)))
def find(i):
    while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
    return i
for col in ["arxiv","doi","ntitle"]:
    first = {}
    for i, v in enumerate(df[col]):
        if not v or (col == "ntitle" and len(v) < 20): continue
        if v in first: parent[find(i)] = find(first[v])
        else: first[v] = i
df["group"] = [find(i) for i in range(len(df))]
rows = []
for g, sub in df.groupby("group"):
    sub = sub.assign(_p=(sub["source"] != "openalex").astype(int)).sort_values("_p")
    best = sub.iloc[0].to_dict()
    for col in ["doi","arxiv","abstract","venue","authors","year"]:
        vals = [v for v in sub[col] if v]
        if vals: best[col] = max(vals, key=len) if col == "abstract" else (best[col] or vals[0])
    srcs = set()
    for _, r in sub.iterrows():
        srcs |= set(r["_prevsrc"].split(",")) if r["source"] == "prev" else {"openalex"}
    best["sources"] = ",".join(sorted(x for x in srcs if x))
    best["all_dois"] = ",".join(sorted(set(v for v in sub["doi"] if v)))
    rows.append(best)
out = pd.DataFrame(rows)
out["year_n"] = pd.to_numeric(out["year"], errors="coerce")
out = out.sort_values(["year_n","ntitle"], ascending=[False, True]).reset_index(drop=True)
out.insert(0, "rec_id", [f"R{i+1:04d}" for i in range(len(out))])
keep = ["rec_id","title","year","authors","venue","type","doi","arxiv","sources","all_dois","abstract","language","cited_by","url"]
out = out[keep]
out.to_csv(sys.argv[4], index=False, encoding="utf-8-sig")
print(len(df), "records in,", len(out), "unique")
print(out["sources"].value_counts())
print((out["abstract"]=="").sum(), "without abstract")
print(s.seed_recall(out.assign(all_dois=out["all_dois"])))
