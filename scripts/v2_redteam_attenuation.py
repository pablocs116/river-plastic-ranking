"""Red-team 2: can noise in Meijer's estimates alone (attenuation / regression dilution)
explain a calibration slope < 1?

Classical errors-in-variables: log E = log T + u, u ~ N(0, su). If Meijer is unbiased
(obs ~ T), OLS slope of log obs on log E is lambda = var(log T) / var(log E) < 1.
- su range: 0.2 / 0.4 / 0.6 dex. 0.6 = Meijer 2021 S3 68 % model band (median
  log10(mid/low) = 0.57, log10(high/mid) = 0.62); that band is derived from obs/model scatter,
  so it includes observation error and is an upper bound on model noise.
- For each su: expected slope under an unbiased Meijer (analytic lambda and simulation with
  our 64 log E values), and the attenuation-corrected slope b / lambda (regression calibration)
  with a country-cluster bootstrap CI.
Run for the uncorrected and the seasonally corrected (k=1, Meijer factor) observations.
Output: results/v2/redteam_attenuation.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, cluster_bootstrap  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'
rng = np.random.default_rng(7)


def main():
    d0 = load_obs()
    s = pd.read_csv(RES / 'redteam_seasonality_obs.csv').set_index('name')['season_factor']
    d1 = d0.copy()
    d1['obs_annual'] = d0['obs_annual'] / d0['name'].map(s)
    rows = []
    for lab, d in [('uncorrected', d0), ('seasonal k=1', d1)]:
        lx = np.log10(d['E_plastic_only'].values)
        vx = lx.var(ddof=1)
        b = LogLog('E_plastic_only').fit(d).coef_[1]
        boot_b = cluster_bootstrap(LogLog('E_plastic_only'), d, n_boot=2000)[:, 1]
        for su in (0.0, 0.2, 0.4, 0.6):
            lam = max(vx - su ** 2, 1e-9) / vx
            # simulation: true logT with var vx - su^2 around our sample, Meijer unbiased, obs noise 0.3 dex
            sims = []
            for _ in range(2000):
                t = rng.normal(lx.mean(), np.sqrt(vx - su ** 2), len(lx)) if su > 0 else lx
                e = t + rng.normal(0, su, len(lx))
                y = t + rng.normal(0, 0.3, len(lx))
                sims.append(np.polyfit(e, y, 1)[0])
            sims = np.array(sims)
            corr = boot_b / lam
            rows.append(dict(obs=lab, su_dex=su, var_logE=vx, lambda_=lam,
                             slope_if_meijer_unbiased=np.median(sims),
                             sim_lo=np.percentile(sims, 2.5), sim_hi=np.percentile(sims, 97.5),
                             b_observed=b, b_corrected=b / lam,
                             b_corr_lo=np.percentile(corr, 2.5), b_corr_hi=np.percentile(corr, 97.5),
                             p_bcorr_lt_1=(corr < 1).mean()))
    f = pd.DataFrame(rows)
    RES.mkdir(parents=True, exist_ok=True)
    f.to_csv(RES / 'redteam_attenuation.csv', index=False)
    pd.set_option('display.width', 220)
    print(f.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
