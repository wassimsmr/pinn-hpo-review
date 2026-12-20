"""Reproduces the summary counts of the review (Tables 1-2) from fulltext/extraction.csv.
Run from the analysis/ folder:  python analyse.py"""
import pandas as pd, re
e=pd.read_csv('../fulltext/extraction.csv',dtype=str).fillna('')
f=pd.read_csv('../data/records_unique.csv',dtype=str).fillna('')
i=e[e.ft_decision=="include"].merge(f[['rec_id','year','venue','title']],on='rec_id',how='left').fillna("")
yr={'E3':'2026','S1':'2026'}; i['year']=i.apply(lambda r: r.year or yr.get(r.rec_id,''),axis=1)
def fam(m):
    m=m.lower()
    if 'llm' in m: return 'LLM-guided'
    if 'gradient-based' in m or 'darts' in m: return 'Gradient-based NAS'
    if 'reinforcement' in m: return 'RL-based'
    if 'comparison' in m: return 'Several (comparative)'
    if 'evolution' in m or 'swarm' in m or 'genetic' in m or 'hybrid' in m: return 'Evolutionary / swarm'
    if 'bayes' in m or 'bohb' in m or 'evidence' in m: return 'Bayesian optimisation'
    if 'grid' in m: return 'Grid / exhaustive'
    if 'bandit' in m: return 'Bandit / multi-fidelity'
    if 'proxy' in m or 'random' in m: return 'Other (proxy / random-based)'
    return 'Other'
i['fam']=i.method_family.map(fam)
def crit(c):
    if 'REF' in c: return 'Reference solution used'
    if re.search(r'unclear|^NR',c): return 'Not reported / unclear'
    if 'MD' in c or 'VD' in c: return 'Held-out measured/validation data'
    if 'HR' in c: return 'Held-out residual'
    if 'proxy' in c: return 'Training-free proxy'
    return 'Training loss / residual'
i['crit']=i.selection_criterion.map(crit)
i['base']=i.baselines.str.contains(r'random|grid search|\bBO\b|TPE|Bayes|SMAC|HyperOpt|Hyperband|NAS|PINNs/GA|JADE|DPSTE|PINNsAgent|Nelder|bandit',case=False).map({True:'Other search method(s)',False:'Default/manual or none'})
i['eq']=i.equal_budget.str.lower().str.startswith('yes').map({True:'yes',False:'no / NR / NA'})
def runs(x):
    m=re.search(r'(\d+)',x)
    if not m: return 'NR'
    n=int(m.group(1)); return '1' if n==1 else ('2–4' if n<5 else '≥5')
i['runs']=i.n_search_runs.map(runs)
i['stat']=i.stat_test.str.contains('Wilcoxon|Kruskal|Friedman|bootstrap',case=False).map({True:'yes',False:'no'})
i['code_']=i.code.str.lower().str.startswith('yes').map({True:'yes',False:'no / NR'})
def pre(r):
    v=(r.venue or '').lower(); s=r.ft_source.lower()
    if r.rec_id=='S1': return 'peer-reviewed'
    if r.rec_id=='E3': return 'conference abstract'
    if 'thesis' in s or 'abstract' in s or 'figshare' in s or 'zenodo' in s: return 'grey'
    if v in ('','arxiv','arxiv.org') or 'arxiv' in v or 'ssrn' in v or 'preprint' in v or 'chemrxiv' in v: return 'preprint'
    return 'peer-reviewed'
i['pre']=i.apply(pre,axis=1)
i['mf']=i.multi_fidelity.str.lower().str.startswith('yes').map({True:'yes',False:'no'})
i.to_csv('../fulltext/audit_coded_regenerated.csv',index=False)
for c,t in [('year','Year'),('pre','Publication status'),('fam','Method family'),('crit','Selection criterion'),('base','Baselines'),('eq','Equal budgets stated'),('runs','Independent search runs'),('stat','Statistical test / CI'),('code_','Code public'),('mf','Multi-fidelity')]:
    v=i[c].value_counts(); print(f"\n{t}:"); print('; '.join(f"{k}: {n}" for k,n in v.items()))
print('\nCross: family x criterion'); print(pd.crosstab(i.fam,i.crit))
print('\nREF by status'); print(pd.crosstab(i.pre,i.crit=='Reference solution used'))
