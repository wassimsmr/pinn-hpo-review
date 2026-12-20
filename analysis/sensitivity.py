"""Best/worst-case check for the 21 full texts that could not be retrieved.
Run from the analysis/ folder:  python sensitivity.py
Scenario A: 14 of the 21 would have been eligible (inclusion rates among assessed texts:
core 47/54, uncertain-core 9/23). Scenario B: all 21 eligible (extreme).
For each scenario the share is computed with none / all of the missing studies having the
property; 'like-PR' assumes they behave like the included peer-reviewed studies."""
import pandas as pd
c = pd.read_csv('../fulltext/audit_coded.csv', dtype=str).fillna('')
leak_free = ['Training loss / residual', 'Held-out measured/validation data', 'Held-out residual', 'Training-free proxy']
four = (c['crit'].isin(leak_free) & (c['base'] == 'Other search method(s)')
        & c['runs'].isin(['2–4', '≥5']) & (c['eq'] == 'yes'))
items = {
    'Reference solution used': c['crit'] == 'Reference solution used',
    'Reference in search objective': c['ref_subtype'] == 'search objective',
    'Other search method as baseline': c['base'] == 'Other search method(s)',
    'Equal budgets stated': c['eq'] == 'yes',
    'Statistical procedures': c['stat'] == 'yes',
    'Code public': c['code_'] == 'yes',
    'All four requirements': four,
}
pr = c['pre'] == 'peer-reviewed'
N, mA, mB = len(c), 14, 21
for k, v in items.items():
    n = int(v.sum()); p = v[pr].mean()
    print(f"{k:32s} {n:2d}/{N} {n/N:5.1%} | A: {n/(N+mA):5.1%}-{(n+mA)/(N+mA):5.1%}, "
          f"like-PR {(n+p*mA)/(N+mA):5.1%} | B: {n/(N+mB):5.1%}-{(n+mB)/(N+mB):5.1%}")
