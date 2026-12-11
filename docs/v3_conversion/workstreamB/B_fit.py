"""Fit B1/B2/B3 on the primary set and score leave-one-study-out (prereg sections 3-4)."""
import csv, math, sys, json, collections
import numpy as np
from scipy.optimize import minimize_scalar
D = '/mnt/project-files/v3_conversion/workstreamB/'
REF = 'item_mass_reference_v2.csv' if '--v2' in sys.argv else 'item_mass_reference.csv'
SEL = sys.argv[1] if len(sys.argv) > 1 else 'primary'   # which class set to use (sensitivities pass a list)
classes = SEL.split('+')
ref = [x for x in csv.DictReader(open(D + REF, encoding='utf-8')) if x['class'] in classes and x['mean_g_used']]
drop_wet = '--drywet' in sys.argv
if drop_wet: ref = [x for x in ref if x['mass_state'] != 'wet']
LN10 = math.log(10)

def rows_of(study): return [x for x in ref if x['study'] == study]
def xcut(x):
    c = x['cutoff_used_cm']
    return (math.log10(float(c) / 2.5), 0.0) if c not in ('', None) else (0.0, 0.1**2)
def hic(x): return float(x['HIC'] or 0)

def study_table(rs):
    by = collections.defaultdict(list)
    for x in rs: by[x['study']].append(x)
    T = []
    for s, xs in by.items():
        y = np.array([math.log10(float(x['mean_g_used'])) for x in xs])
        n = [float(x['n_items']) if x['n_items'] not in ('', None) else float('nan') for x in xs]
        w = np.array([math.log10(v + 1) if v == v and v > 0 else np.nan for v in n])
        w = np.where(np.isnan(w), np.nanmedian(w) if np.any(~np.isnan(w)) else 1.0, w)
        ys = float(np.sum(w * y) / np.sum(w))
        v = float(np.var(y, ddof=1) / len(y)) if len(y) > 1 else 0.0
        v = max(v, 0.05**2)
        xc = [xcut(x) for x in xs]
        cut = float(np.mean([a for a, b in xc])); vin = float(np.mean([b for a, b in xc]))
        T.append(dict(study=s, y=ys, v=v, cut=cut, vin=vin, hic=hic(xs[0]), k=len(xs)))
    return T

def reml(y, v, X):
    def nll(t2):
        W = 1 / (v + t2); XtWX = X.T @ (W[:, None] * X)
        b = np.linalg.solve(XtWX, X.T @ (W * y)); r = y - X @ b
        return 0.5 * (np.sum(np.log(v + t2)) + np.log(np.linalg.det(XtWX)) + np.sum(W * r * r))
    t2 = minimize_scalar(nll, bounds=(0, 4), method='bounded').x if len(y) > X.shape[1] + 1 else 0.0
    W = 1 / (v + t2); XtWX = X.T @ (W[:, None] * X); cov = np.linalg.inv(XtWX)
    b = cov @ (X.T @ (W * y))
    return b, cov, t2

def design(T, fam, drop):
    cols = [np.ones(len(T))]
    if fam == 'B2':
        if 'cut' not in drop: cols.append(np.array([t['cut'] for t in T]))
        if 'hic' not in drop: cols.append(np.array([1 - t['hic'] for t in T]))
    return np.column_stack(cols)

def b2_drops(T):
    drop = set()
    nh = sum(t['hic'] for t in T)
    if nh < 3 or len(T) - nh < 3: drop.add('hic')
    cuts = [t['cut'] for t in T]
    if max(cuts) - min(cuts) < 0.5: drop.add('cut')
    return drop

def fit(T, fam):
    drop = b2_drops(T) if fam == 'B2' else set()
    y = np.array([t['y'] for t in T]); v = np.array([t['v'] + (t['vin'] if fam == 'B2' else 0) for t in T])
    X = design(T, fam, drop)
    b, cov, t2 = reml(y, v, X)
    return dict(b=b, cov=cov, t2=t2, drop=drop, fam=fam)

def predict(F, x_row):
    xc, vin = xcut(x_row)
    z = [1.0]
    if F['fam'] == 'B2':
        if 'cut' not in F['drop']: z.append(xc)
        if 'hic' not in F['drop']: z.append(1 - hic(x_row))
    z = np.array(z); mu = float(z @ F['b']); se2 = float(z @ F['cov'] @ z)
    if F['fam'] == 'B2' and 'cut' not in F['drop']: se2 += (F['b'][1] ** 2) * vin
    return mu, math.sqrt(F['t2'] + se2)

# ---------- B3 ----------
CATS = ['film_soft', 'rigid_hard', 'bottles', 'food_containers_cups', 'foam', 'other']
B3_IDS = {'EU01': 'gnann2026', 'EU03': 'rotterdam_pool', 'EU08': 'rotterdam_pool', 'EU09': 'ruiz2022',
          'asia_006': 'cordova2019', 'asia_007': 'cordova2019', 'asia_008': 'cordova2019',
          'asia_015': 'cordova2022', 'asia_016': 'cordova2022', 'asia_017': 'cordova2022',
          **({'asia_003': 'vanemmerik2019'} if '--v2' in sys.argv else {})}
def load_cats():
    import glob
    C = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))
    for f in glob.glob(D + 'agents/*_categories.csv') + (glob.glob(D + 'agents_r1/r2_categories.csv') if '--v2' in sys.argv else []):
        for x in csv.DictReader(open(f, encoding='utf-8-sig')):
            if x['ref_id'] in B3_IDS:
                try: n = float(x['n_items']); m = float(x['mass_g'])
                except: continue
                C[x['ref_id']][x['category_B']][0] += n; C[x['ref_id']][x['category_B']][1] += m
    return C
def b3_scores(F1_by_fold):
    C = load_cats()
    if drop_wet: [C.pop(k) for k in list(C) if k == 'EU01']
    studies = sorted(set(B3_IDS[k] for k in C))
    res = []
    for s in studies:
        # category means per training study (log), random effects per category
        mc = {}
        for c in CATS:
            ys = collections.defaultdict(list)
            for rid, cc in C.items():
                st = B3_IDS[rid]
                if st == s or c not in cc or cc[c][0] <= 0 or cc[c][1] <= 0: continue
                ys[st].append(math.log10(cc[c][1] / cc[c][0]))
            if len(ys) >= 2:
                yy = np.array([np.mean(v) for v in ys.values()]); vv = np.full(len(yy), 0.05**2)
                b, cov, t2 = reml(yy, vv, np.ones((len(yy), 1)))
                mc[c] = 10 ** (b[0] + 0.5 * t2 * LN10)  # arithmetic-mean correction (prereg)
        for rid, cc in C.items():
            if B3_IDS[rid] != s: continue
            ntot = sum(cc[c][0] for c in cc); obs = math.log10(sum(cc[c][1] for c in cc) / ntot)
            mu1 = F1_by_fold[s][0]
            pred = sum(cc[c][0] / ntot * mc.get(c, 10 ** mu1) for c in cc)
            res.append(dict(study=s, ref_id=rid, obs=obs, pred=math.log10(pred), pred_B1=mu1))
    return res

def score(res, key='pred', sd=None):
    by = collections.defaultdict(list)
    for r in res: by[r['study']].append(r)
    ae = [np.mean([abs(r[key] - r['obs']) for r in v]) for v in by.values()]
    se = [np.mean([r[key] - r['obs'] for r in v]) for v in by.values()]
    w2 = [np.mean([abs(r[key] - r['obs']) < math.log10(2) for r in v]) for v in by.values()]
    w3 = [np.mean([abs(r[key] - r['obs']) < math.log10(3) for r in v]) for v in by.values()]
    out = dict(n_studies=len(by), MdAE=float(np.median(ae)), within2=float(np.mean(w2)), within3=float(np.mean(w3)), bias=float(np.mean(se)))
    if sd:
        cov = [np.mean([abs(r[key] - r['obs']) < 1.645 * r[sd] for r in v]) for v in by.values()]
        out['cov90'] = float(np.mean(cov))
    return out

T = study_table(ref)
studies = [t['study'] for t in T]
res = {'B1': [], 'B2': []}; folds = {}
for s in studies:
    Ttr = [t for t in T if t['study'] != s]
    for fam in ('B1', 'B2'):
        F = fit(Ttr, fam)
        if fam == 'B1': folds[s] = (F['b'][0], F['t2'])
        for x in rows_of(s):
            mu, sd = predict(F, x)
            res[fam].append(dict(study=s, ref_id=x['ref_id'], obs=math.log10(float(x['mean_g_used'])), pred=mu, sd=sd))
full = {fam: fit(T, fam) for fam in ('B1', 'B2')}
report = {'set': SEL + (' drop_wet' if drop_wet else ''), 'n_rows': len(ref), 'n_studies': len(T),
          'studies': {t['study']: dict(y=round(t['y'], 3), g=round(10 ** t['y'], 2), k=t['k'], cut=round(t['cut'], 2), HIC=t['hic']) for t in T}}
for fam in ('B1', 'B2'):
    F = full[fam]
    report[fam] = dict(coef=[round(float(c), 3) for c in F['b']], se=[round(float(math.sqrt(F['cov'][i, i])), 3) for i in range(len(F['b']))],
                       tau=round(math.sqrt(F['t2']), 3), dropped=sorted(F['drop']), LOSO=score(res[fam], sd='sd'))
r3 = b3_scores(folds)
if len({r['study'] for r in r3}) >= 4:
    report['B3'] = dict(LOSO=score(r3), B1_same_studies=score(r3, 'pred_B1'),
                        B2_same_studies=score([r for r in res['B2'] if r['study'] in {q['study'] for q in r3}], sd='sd'),
                        rows=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in r3])
else:
    report['B3'] = 'not attempted (<4 category studies)'
report['loso_rows'] = {fam: [{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in res[fam]] for fam in res}
print(json.dumps({k: v for k, v in report.items() if k != 'loso_rows'}, indent=1))
tag = SEL.replace('+', '_') + ('_drywet' if drop_wet else '') + ('_v2' if '--v2' in sys.argv else '')
json.dump(report, open(D + f'B_fit_{tag}.json', 'w'), indent=1)
