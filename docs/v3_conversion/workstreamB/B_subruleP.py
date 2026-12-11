"""Sub-rule P: pooled plastic item share (logit random effects) with LOSO, prereg section 5."""
import csv, math, collections, json, numpy as np
from scipy.optimize import minimize_scalar
D = '/mnt/project-files/v3_conversion/workstreamB/'
r = [x for x in csv.DictReader(open(D + 'item_mass_reference.csv')) if x['plastic_item_share'] and x['layer'] in ('surface', 'mixed')
     and x['class'] not in ('sens_bank', 'depth') and x['qc_reason'][:4] not in ('QC a', 'QC b') and x['study_key'] != 'treilles2021']  # QC a (stormwater), b (mesh<5 mm)
by = collections.defaultdict(list)
for x in r:
    p = min(max(float(x['plastic_item_share']), 0.01), 0.99)
    by[x['study_key']].append(math.log(p / (1 - p)))
S = {k: float(np.mean(v)) for k, v in by.items()}
def re(y):
    y = np.array(y); v = np.full(len(y), 0.05**2)
    nll = lambda t: 0.5 * (np.sum(np.log(v + t)) + np.log(np.sum(1 / (v + t))) + np.sum((y - np.sum(y / (v + t)) / np.sum(1 / (v + t)))**2 / (v + t)))
    t2 = minimize_scalar(nll, bounds=(0, 10), method='bounded').x
    w = 1 / (v + t2); return float(np.sum(w * y) / np.sum(w)), t2, 1 / np.sum(w)
inv = lambda z: 1 / (1 + math.exp(-z))
mu, t2, se2 = re(list(S.values()))
err = []
for k in S:
    m, _, _ = re([v for kk, v in S.items() if kk != k])
    err.append(abs(math.log10(inv(m)) - math.log10(inv(S[k]))))
sd = math.sqrt(t2 + se2)
out = dict(studies={k: round(inv(v), 3) for k, v in S.items()}, P=round(inv(mu), 3), P_5=round(inv(mu - 1.645 * sd), 3), P_95=round(inv(mu + 1.645 * sd), 3),
           logit_mu=round(mu, 3), logit_sd=round(sd, 3), LOSO_MdAE_dex=round(float(np.median(err)), 3), LOSO_within2=round(float(np.mean([e < math.log10(2) for e in err])), 3))
print(json.dumps(out, indent=1)); json.dump(out, open(D + 'B_subruleP.json', 'w'), indent=1)
