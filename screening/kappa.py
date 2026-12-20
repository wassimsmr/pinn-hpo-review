"""Cohen's kappa between LLM pre-screening and the author's blinded screening (100 records).
Run from the screening/ folder:  python kappa.py"""
import pandas as pd
from sklearn.metrics import cohen_kappa_score
d = pd.read_csv('reliability_sample.csv', dtype=str).fillna('')
m = d.llm_code_at_sampling.map(lambda c: {'C': 'I-core', 'U': 'I-use', 'Q': '?'}.get(c, 'E'))
a = d.author_decision
core = lambda x: 'core' if x == 'I-core' else 'no'
inc = lambda x: 'E' if x == 'E' else 'I'
print('4 categories: agreement %.2f, kappa %.3f' % ((m == a).mean(), cohen_kappa_score(m, a)))
print('core vs not : agreement %.2f, kappa %.3f' % ((m.map(core) == a.map(core)).mean(), cohen_kappa_score(m.map(core), a.map(core))))
print('incl vs excl: agreement %.2f, kappa %.3f' % ((m.map(inc) == a.map(inc)).mean(), cohen_kappa_score(m.map(inc), a.map(inc))))
