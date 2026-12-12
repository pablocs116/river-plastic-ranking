"""Workstream S: size-dependent item mass. Fit S0/S1/S2 at study level, LOSO (S prereg sections 2-3).

Run from the repo root:  .river-env/bin/python scripts/v3_S_size_item_mass.py
Docs: docs/v3_conversion/workstreamS/S_preregistration.md, S_final_rule.md
"""
import csv, math, json, collections
import numpy as np
from scipy.optimize import minimize_scalar
REF_CSV = 'data/reference/v3/item_mass_reference_v2.csv'
Q_CSV = 'docs/v3_conversion/workstreamS/q_reference.csv'
OUT_JSON = 'docs/v3_conversion/workstreamS/S_fit.json'
# NOTE: the reference CSV has duplicated column names (class, study, cutoff_used_cm, HIC, mean_g_used);
# csv.DictReader keeps the last occurrence, which is what the frozen fit used.
ref = [x for x in csv.DictReader(open(REF_CSV, encoding='utf-8'))
       if x['class'] == 'primary' and x['mean_g_used']]
Q = {r['ref_id']: r for r in csv.DictReader(open(Q_CSV))}
VQ = {'low': 0.5**2, 'med': 0.15**2, 'high': 0.05**2}
for x in ref:
    q = Q[x['ref_id']]; x['xq'] = math.log10(float(q['Q_m3s']) / 100); x['vq'] = VQ[q['q_quality']]
def xcut(x):
    c = x['cutoff_used_cm']
    return (math.log10(float(c) / 2.5), 0.0) if c not in ('', None) else (0.0, 0.1**2)

def study_table(rs):
    by = collections.defaultdict(list)
    for x in rs: by[x['study']].append(x)
    T = []
    for s, xs in by.items():
        y = np.array([math.log10(float(x['mean_g_used'])) for x in xs])
        n = [float(x['n_items']) if x['n_items'] else float('nan') for x in xs]
        w = np.array([math.log10(v + 1) if v == v and v > 0 else np.nan for v in n])
        w = np.where(np.isnan(w), np.nanmedian(w) if np.any(~np.isnan(w)) else 1.0, w)
        ys = float(np.sum(w * y) / np.sum(w))
        v = max(float(np.var(y, ddof=1) / len(y)) if len(y) > 1 else 0.0, 0.05**2)
        xc = [xcut(x) for x in xs]
        T.append(dict(study=s, y=ys, v=v, cut=float(np.mean([a for a, b in xc])), vin=float(np.mean([b for a, b in xc])),
                      xq=float(np.sum(w * np.array([x['xq'] for x in xs])) / np.sum(w)),
                      vq=float(np.mean([x['vq'] for x in xs])) / len(xs) if len(set(x['ref_id'] for x in xs)) > 1 else float(np.mean([x['vq'] for x in xs]))))
    return T

def reml(y, v, X):
    def nll(t2):
        W = 1 / (v + t2); XtWX = X.T @ (W[:, None] * X)
        b = np.linalg.solve(XtWX, X.T @ (W * y)); r = y - X @ b
        return 0.5 * (np.sum(np.log(v + t2)) + np.log(np.linalg.det(XtWX)) + np.sum(W * r * r))
    t2 = minimize_scalar(nll, bounds=(0, 4), method='bounded').x if len(y) > X.shape[1] + 1 else 0.0
    W = 1 / (v + t2); cov = np.linalg.inv(X.T @ (W[:, None] * X)); b = cov @ (X.T @ (W * y))
    return b, cov, t2

def fit(T, fam):
    y = np.array([t['y'] for t in T])
    cols = [np.ones(len(T))]
    if fam in ('S1', 'S2'): cols.append(np.array([t['xq'] for t in T]))
    if fam == 'S2': cols.append(np.array([t['cut'] for t in T]))
    X = np.column_stack(cols); g = 0.0; bc = 0.0
    for _ in range(5):  # errors-in-covariate inflation of v, iterated
        v = np.array([t['v'] + (g**2 * t['vq'] if fam != 'S0' else 0) + (bc**2 + 0) * t['vin'] for t in T])
        b, cov, t2 = reml(y, v, X)
        g = b[1] if fam != 'S0' else 0.0; bc = b[2] if fam == 'S2' else 0.0
    return dict(b=b, cov=cov, t2=t2, fam=fam)

def predict(F, xq, vq, cut=0.0, vin=0.0):
    z = [1.0] + ([xq] if F['fam'] != 'S0' else []) + ([cut] if F['fam'] == 'S2' else [])
    z = np.array(z); mu = float(z @ F['b']); se2 = float(z @ F['cov'] @ z)
    if F['fam'] != 'S0': se2 += F['b'][1]**2 * vq
    if F['fam'] == 'S2': se2 += F['b'][2]**2 * vin
    return mu, math.sqrt(F['t2'] + se2)

def loso(fam):
    studies = sorted(set(x['study'] for x in ref)); out = []
    for s in studies:
        F = fit(study_table([x for x in ref if x['study'] != s]), fam)
        errs, cov = [], []
        for x in [x for x in ref if x['study'] == s]:
            c, vin = xcut(x); mu, sd = predict(F, x['xq'], x['vq'], c, vin)
            e = mu - math.log10(float(x['mean_g_used'])); errs.append(e); cov.append(abs(e) <= 1.645 * sd)
        out.append(dict(study=s, err=float(np.mean(errs)), abs=float(np.mean(np.abs(errs))), cov=float(np.mean(cov))))
    a = np.array([o['abs'] for o in out]); e = np.array([o['err'] for o in out])
    return dict(MdAE=float(np.median(a)), x2=float(np.mean(a <= math.log10(2))), x3=float(np.mean(a <= math.log10(3))),
                bias=float(np.mean(e)), cov90=float(np.mean([o['cov'] for o in out])), folds=out)

def within_study():
    # row level, study fixed effects, weights log n; only studies with >=2 distinct Q
    by = collections.defaultdict(list)
    for x in ref: by[x['study']].append(x)
    Y, Xq, W, S = [], [], [], []
    for s, xs in by.items():
        if len(set(x['xq'] for x in xs)) < 2: continue
        for x in xs:
            Y.append(math.log10(float(x['mean_g_used']))); Xq.append(x['xq']); S.append(s)
            W.append(math.log10(float(x['n_items']) + 1) if x['n_items'] else 2.0)
    ss = sorted(set(S)); X = np.column_stack([np.array(Xq)] + [np.array([1.0 if t == u else 0 for t in S]) for u in ss])
    Y = np.array(Y); W = np.array(W)
    XtWX = X.T @ (W[:, None] * X); b = np.linalg.solve(XtWX, X.T @ (W * Y)); r = Y - X @ b
    s2 = float(np.sum(W * r * r) / (len(Y) - X.shape[1])); cov = s2 * np.linalg.inv(XtWX)
    return dict(gamma_w=float(b[0]), se=float(math.sqrt(cov[0, 0])), studies=ss, n=len(Y))

if __name__ == '__main__':
    T = study_table(ref); R = {}
    for fam in ('S0', 'S1', 'S2'):
        F = fit(T, fam); L = loso(fam)
        se = np.sqrt(np.diag(F['cov']))
        R[fam] = dict(b=F['b'].tolist(), se=se.tolist(), tau=math.sqrt(F['t2']), **{k: v for k, v in L.items()})
        print(fam, 'b', np.round(F['b'], 3), 'se', np.round(se, 3), 'tau %.3f' % math.sqrt(F['t2']),
              '| LOSO MdAE %.3f x2 %.2f x3 %.2f bias %+.3f cov %.2f' % (L['MdAE'], L['x2'], L['x3'], L['bias'], L['cov90']))
    R['within'] = within_study(); print('within-study', R['within'])
    print('studies:'); [print('  %-20s y=%.2f xq=%+.2f' % (t['study'], t['y'], t['xq'])) for t in sorted(T, key=lambda t: t['xq'])]
    json.dump(R, open(OUT_JSON, 'w'), indent=1)
