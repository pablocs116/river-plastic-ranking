"""V3 L4 red-teams: why do the method offsets appear, and what explains the V2-vs-V3 slope difference?

Tests (all on the V3 analysis units of scripts/v3_revalidate.py, Tobit likelihood of v3_revalidate2.py):
  1. attenuation   expected OLS slope if Meijer were unbiased but noisy (sigma_u 0.2/0.4/0.6 dex), for the
                   V2 S3 and the V3 range of log Meijer: lambda = 1 - sigma_u^2 / var(log E).
  2. paired        same outfall measured by different methods (any variant role): method contrast at fixed
                   river, so not confounded with river size or region.
  3. covariates    one covariate at a time added to log obs = a + b log E + c z (Tobit, unit bootstrap):
                   mass basis, region, site position (upstream fraction, distance to mouth), seasonal coverage,
                   size cut-off, upland area at fixed E (size-dependent undercount, V2 red-team 7), match snap.
  5. within groups  slopes inside region/method-homogeneous groups vs the attenuation their log-E spread implies
  6. method x region  surface counting and Europe as joint offsets at slope 1
  4. counterfactual  if the paired visual-vs-net contrast is a general visual undercount, add it back to the
                   visual units and refit: does the method offset vanish, and what happens to the slope?
Outputs data/reference/v3/redteam_{attenuation,paired,covariates,counterfactual}.csv
Run with the venv: .river-env/bin/python scripts/v3_redteam.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from v3_revalidate import REF, units, vis_out  # noqa: E402
from v3_revalidate2 import tobit, v2_units  # noqa: E402

N_BOOT = 300
rng = np.random.default_rng(11)
SAME_REACH_KM = 500  # paired contrast: non-visual sites farther than this from the mouth are another reach
EUROPE = {'DEU', 'NLD', 'FRA', 'ITA', 'ESP', 'PRT', 'GBR', 'IRL', 'BEL', 'ROU', 'POL', 'GRC', 'HRV', 'ALB',
          'MNE', 'GEO', 'TUR', 'BGR', 'UKR', 'AUT', 'CHE', 'SVN', 'DNK', 'SWE', 'NOR', 'FIN'}


# Site-position covariates that the HydroRIVERS match gets wrong (2026-12-19). The Weser site (Bremerhaven) lies
# ~25 km past the end of the HydroRIVERS main stem, so the outfall override keeps a 330 km2 snapped reach
# (upstream_area_frac 0.007); the site is at the outlet, so all of the basin drains past it.
COV_OVERRIDES = {'stibora2026_weser': dict(upstream_area_frac=1.0, site_dist_to_mouth_km=0.0)}


def unit_covariates(q, d):
    # only the rows that enter the unit (model_test == 'y'): upstream_site / variant rows of the same unit
    # (e.g. Procop's Gruia and Moldova Veche, 930-1140 km up the Danube) must not move the Isaccea site position
    q = q[q.analysis_unit.isin(d.analysis_unit) & q.model_test.eq('y')].copy()
    for oid, kv in COV_OVERRIDES.items():
        for c, v in kv.items():
            q.loc[q.obs_id == oid, c] = v
    f = lambda s: s.iloc[0] if s.nunique() <= 1 else s.mode().iloc[0]
    agg = q.groupby('analysis_unit').agg(
        mass_basis=('mass_basis', f), coverage=('coverage', lambda s: float(s.eq('full_year').mean())), size_cutoff_cm=('size_cutoff_cm', 'median'),
        upstream_area_frac=('upstream_area_frac', 'mean'), dist_to_mouth_km=('site_dist_to_mouth_km', 'mean'),
        upland_km2=('outlet_upland_km2', 'max'), snap_km=('snap_km', 'max'), source_key=('source_key', f))
    d = d.merge(agg, left_on='analysis_unit', right_index=True, how='left')
    d['europe'] = d.country.isin(EUROPE)
    return d


def fit_cov(d, z, name):
    k = z.notna().values
    d, z = d[k].reset_index(drop=True), z[k].astype(float).values
    if np.nanstd(z) == 0 or len(d) < 8:
        return None
    x = np.log10(d.meijer_t_yr.values)
    X = np.column_stack([np.ones(len(d)), x, z])
    y, s, c = np.log10(d.obs_t_yr.values), d.sigma_dex.values, d.censored.values
    p, _ = tobit(X, y, s, c)
    bs = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(d), len(d))
        if np.linalg.matrix_rank(X[i]) < 3 or (~c[i]).sum() < 4:
            continue
        bs.append(tobit(X[i], y[i], s[i], c[i], start=p)[0][:3])
    bs = np.array(bs)
    return dict(covariate=name, n_units=len(d), n_censored=int(c.sum()), coef=p[2],
                ci_lo=np.percentile(bs[:, 2], 2.5), ci_hi=np.percentile(bs[:, 2], 97.5),
                slope_with_cov=p[1], slope_ci_lo=np.percentile(bs[:, 1], 2.5), slope_ci_hi=np.percentile(bs[:, 1], 97.5),
                scatter_dex=np.exp(p[-1]))


def main():
    q = pd.read_csv(REF / 'observations_qc.csv')
    d = unit_covariates(q, units(q))
    v2 = v2_units()

    # 1. attenuation
    at = []
    for name, lx in [('V2 S3 (64)', np.log10(v2.meijer_t_yr)), ('V2 S3 without Japan', np.log10(v2[v2.country != 'JPN'].meijer_t_yr)),
                     ('V3 units', np.log10(d.meijer_t_yr)), ('V3 surface_visual', np.log10(d[d.method_class == 'surface_visual'].meijer_t_yr))]:
        for su in (0.2, 0.4, 0.6):
            at.append(dict(set=name, n=len(lx), sd_logE=lx.std(), sigma_u=su, expected_slope_if_unbiased=max(1 - su ** 2 / lx.var(), 0)))
    at = pd.DataFrame(at)
    at.to_csv(vis_out(REF / 'redteam_attenuation.csv'), index=False, float_format='%.4g')

    # 2. paired methods at the same outfall (all variant roles; seasonal-annualised plastic t/yr)
    k = (q.plastic_t_yr_ann > 0) & q.outfall_idx.notna() & q.match_status.str.startswith('ok')
    dist = q.set_index('obs_id').site_dist_to_mouth_km
    pr = []
    for o, g in q[k].groupby('outfall_idx'):
        if g.method_class.nunique() < 2:
            continue
        for r in g.itertuples():
            pr.append(dict(outfall_idx=int(o), river=g.river.iloc[0], obs_id=r.obs_id, method_class=r.method_class,
                           variant_role=r.variant_role, plastic_t_yr=r.plastic_t_yr_ann, meijer_t_yr=r.meijer_ton_yr,
                           log_obs_over_meijer=np.log10(r.plastic_t_yr_ann / r.meijer_ton_yr)))
    pr = pd.DataFrame(pr)
    pr.to_csv(vis_out(REF / 'redteam_paired.csv'), index=False, float_format='%.4g')
    # visual vs the primary non-visual estimate at the same outfall
    contrasts = []
    for o, g in pr.groupby('outfall_idx'):
        vis = g[g.method_class == 'surface_visual']
        oth = g[(g.method_class != 'surface_visual') & g.variant_role.isin(['primary', 'upstream_site'])]
        # same reach as the visual site only (visual sites are all < 50 km from the mouth): drop sites more than
        # SAME_REACH_KM from the mouth. Was a name filter for Procop's Gruia / Moldova Veche, which let the round-6
        # Pessenlehner Hainburg / Aschach rows (2,000-2,300 km up the Danube) into the contrast.
        oth = oth[oth.obs_id.map(dist).le(SAME_REACH_KM)]
        if len(vis) and len(oth):
            contrasts.append(dict(river=g.river.iloc[0], visual=np.log10(vis.plastic_t_yr).mean(),
                                  other=np.log10(oth.plastic_t_yr).mean(), other_methods=','.join(sorted(oth.method_class.unique()))))
    contrasts = pd.DataFrame(contrasts)
    contrasts['visual_minus_other_dex'] = contrasts.visual - contrasts.other

    # 3. covariates
    z = {
        'converted mass (vs weighed)': d.mass_basis.eq('converted').astype(float),
        'Europe (vs elsewhere)': d.europe.astype(float),
        'surface_visual (vs other)': d.method_class.eq('surface_visual').astype(float),
        'log10 upstream area fraction': np.log10(d.upstream_area_frac.clip(lower=1e-3)),
        'distance to mouth (100 km)': d.dist_to_mouth_km / 100,
        'full-year coverage (vs partial, snapshot, compiler-annualised)': d.coverage,
        'size cut-off (cm)': d.size_cutoff_cm,
        'log10 upland area (at fixed E)': np.log10(d.upland_km2),
        'snap distance (km)': d.snap_km,
    }
    cv = pd.DataFrame([r for n, v in z.items() if (r := fit_cov(d, v, n)) is not None])
    # region and method together: which one carries the offset?
    both = d.assign(vis=d.method_class.eq('surface_visual').astype(float), eu=d.europe.astype(float))
    X = np.column_stack([np.ones(len(both)), np.log10(both.meijer_t_yr), both.vis, both.eu])
    p, _ = tobit(X, np.log10(both.obs_t_yr.values), both.sigma_dex.values, both.censored.values)
    cv.to_csv(vis_out(REF / 'redteam_covariates.csv'), index=False, float_format='%.4g')

    # 4. counterfactual: add back the paired visual undercount
    cf = []
    shift = -contrasts.visual_minus_other_dex.mean() if len(contrasts) else np.nan
    for name, sh in [('as observed', 0.0), (f'visual + paired contrast ({shift:.2f} dex)', shift),
                     ('visual + 1.0 dex', 1.0)]:
        dd = d.copy()
        vis = dd.method_class == 'surface_visual'
        dd.loc[vis, 'obs_t_yr'] *= 10 ** sh
        Xc = np.column_stack([np.ones(len(dd)), np.log10(dd.meijer_t_yr)])
        y, s, c = np.log10(dd.obs_t_yr.values), dd.sigma_dex.values, dd.censored.values
        pf, _ = tobit(Xc, y, s, c)
        p1, _ = tobit(Xc[:, :1], y - Xc[:, 1], s, c)
        cf.append(dict(scenario=name, slope=pf[1], intercept=pf[0], offset_slope1=p1[0], scatter_dex=np.exp(pf[-1])))
    cf = pd.DataFrame(cf)
    cf.to_csv(vis_out(REF / 'redteam_counterfactual.csv'), index=False, float_format='%.4g')

    with pd.option_context('display.width', 220, 'display.max_columns', 20):
        print('1. ATTENUATION\n', at.round(3).to_string(index=False))
        print('\n2. PAIRED (same outfall)\n', pr.round(3).to_string(index=False))
        print('\n   visual vs non-visual at the same outfall\n', contrasts.round(3).to_string(index=False))
        print('\n3. COVARIATES (one at a time, with log E)\n', cv.round(3).to_string(index=False))
        print(f'\n   visual and Europe together: visual {p[2]:.3f}, Europe {p[3]:.3f}, slope {p[1]:.3f}')
        print('\n   crosstab method x Europe\n', pd.crosstab(d.method_class, d.europe))
        print('\n4. COUNTERFACTUAL\n', cf.round(3).to_string(index=False))




def within_groups():
    """5. slopes inside homogeneous groups vs the attenuation expected from their own log-E spread."""
    q = pd.read_csv(REF / 'observations_qc.csv')
    d = unit_covariates(q, units(q))
    v2 = v2_units()
    groups = {'V3 Europe (32/36 visual)': d[d.europe], 'V3 outside Europe (nets, booms, devices)': d[~d.europe],
              'V3 surface_visual': d[d.method_class == 'surface_visual'], 'V3 all': d,
              'V2 S3 (64)': v2, 'V2 S3 without Japan': v2[v2.country != 'JPN']}
    out = []
    for name, g in groups.items():
        g = g.reset_index(drop=True)
        X = np.column_stack([np.ones(len(g)), np.log10(g.meijer_t_yr)])
        y, s, c = np.log10(g.obs_t_yr.values), g.sigma_dex.values, g.censored.values
        p, _ = tobit(X, y, s, c)
        bs = [tobit(X[i], y[i], s[i], c[i], start=p)[0][1] for i in (rng.integers(0, len(g), len(g)) for _ in range(N_BOOT))
              if np.unique(X[i][:, 1]).size > 3 and (~c[i]).sum() >= 4]
        vx = X[:, 1].var(ddof=1)
        out.append(dict(group=name, n_units=len(g), n_censored=int(c.sum()), sd_logE=np.sqrt(vx), slope=p[1],
                        ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5),
                        expected_if_unbiased_su04=1 - 0.16 / vx, expected_if_unbiased_su06=1 - 0.36 / vx,
                        implied_sigma_u_if_unbiased=np.sqrt(max(1 - p[1], 0) * vx), scatter_dex=np.exp(p[-1])))
    out = pd.DataFrame(out)
    out.to_csv(vis_out(REF / 'redteam_within_groups.csv'), index=False, float_format='%.4g')
    with pd.option_context('display.width', 220, 'display.max_columns', 20):
        print('\n5. WITHIN-GROUP SLOPES vs ATTENUATION\n', out.round(3).to_string(index=False))


def method_by_region():
    """6. surface counting vs region at slope 1 (the attenuation-consistent reading), now that tropical surface
    counts (Saigon, Odaw, camera rivers) exist: offset = a + c_surface * surface + c_eu * Europe."""
    q = pd.read_csv(REF / 'observations_qc.csv')
    d = unit_covariates(q, units(q))
    surf = d.method_class.isin(['surface_visual', 'camera']).astype(float).values
    eu = d.europe.astype(float).values
    x, y = np.log10(d.meijer_t_yr.values), np.log10(d.obs_t_yr.values)
    s, c = d.sigma_dex.values, d.censored.values
    X = np.column_stack([np.ones(len(d)), surf, eu])
    p, _ = tobit(X, y - x, s, c)
    B = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(d), len(d))
        if np.linalg.matrix_rank(X[i]) < 3 or (~c[i]).sum() < 4:
            continue
        B.append(tobit(X[i], (y - x)[i], s[i], c[i], start=p)[0][:3])
    B = np.array(B)
    names = ['offset: capture methods outside Europe', 'surface counting (visual, camera)', 'Europe']
    out = pd.DataFrame(dict(term=names, estimate=p[:3], ci_lo=np.percentile(B, 2.5, axis=0), ci_hi=np.percentile(B, 97.5, axis=0)))
    d['resid_slope1'] = y - x
    cells = d[~d.censored].groupby([d.europe.map({True: 'Europe', False: 'outside Europe'}),
                                    np.where(surf[~c] == 1, 'surface count', 'capture / other')]).resid_slope1.agg(['size', 'median', 'mean'])
    out.to_csv(vis_out(REF / 'redteam_method_by_region.csv'), index=False, float_format='%.4g')
    with pd.option_context('display.width', 200):
        print('\n6. METHOD x REGION at slope 1 (scatter %.3f)\n' % np.exp(p[-1]), out.round(3).to_string(index=False))
        print(cells.round(2))


if __name__ == '__main__':
    main()
    within_groups()
    method_by_region()
