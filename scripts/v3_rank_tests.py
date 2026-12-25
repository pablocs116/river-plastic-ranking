"""V3 rank tests: does a model order rivers the way one campaign measured them?

Within one campaign the method, team and protocol are shared, so the method offset cancels and item counts
(items/h) can be used without converting to mass. For every pair of rivers (distinct model outfalls) measured in
the same campaign we ask whether the predictor puts them in the same order as the measurement.

Predictors: Meijer et al. 2021, Lebreton et al. 2017, and two naive baselines (upstream basin area and discharge
at the outlet, from HydroRIVERS via ranking_v2). A model "earns its keep" for ranking if it beats the baselines.

Statistics:
- per campaign (>= 3 outfalls): Spearman rho and pair concordance C = concordant / (concordant + discordant)
- pooled: concordance over all within-campaign pairs (stratified Kendall); 95 % CI by resampling outfalls within
  campaigns (bootstrap); p-value by permuting the observations within campaigns; campaign-averaged C as well,
  since RIMMEL contributes most pairs
- paired comparison of predictors on the same pairs (bootstrap CI of the difference in C)

Sets:
- main: primary observations at sites draining >= 50 % of the outlet basin (mass, or item counts within a campaign)
- + van Calcar 2019 (items/h, 24 sites without coordinates): linked at river level to the V2 outfall matches of the
  same rivers (Meijer S3 site list), the site nearest the mouth per river. Only rivers whose outfall is not already in
  the main set: since v3.1.0 the database itself matches most van Calcar rivers, and adding them again counts them twice
- sensitivity: without capture devices (lower bounds), without RIMMEL, all sites regardless of basin share; main,
  without RIMMEL (no van Calcar rivers added)
- RIMMEL from its raw session counts (Gonzalez-Fernandez et al. 2021, Supplementary Data 2: items/h per session),
  instead of the Stibora 2026 count->mass harmonisation: (a) items/h as reported, (b) items/h x (observed track width /
  river width), i.e. with any width scaling removed. If the RIMMEL result holds in (b), it is not an artefact of
  the harmonisation scaling with river size.
- van Calcar firm links only: rivers whose site is within 50 km of the mouth and not a canal (drops Ciliwung,
  Pesanggrahan, Seine at Rouen, Saigon in HCMC)

Outputs: data/reference/v3/ranktest_pooled.csv, ranktest_by_campaign.csv, ranktest_units.csv
Run: .river-env/bin/python scripts/v3_rank_tests.py
"""
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
sys.path.insert(0, str(ROOT / 'scripts'))
import v3_other_models  # noqa: E402
import v3_revalidate  # noqa: E402
from v3_revalidate import vis_out  # noqa: E402

PRED = ['meijer', 'lebreton', 'upland_km2', 'discharge_cms']
LABEL = {'meijer': 'Meijer 2021', 'lebreton': 'Lebreton 2017', 'upland_km2': 'basin area', 'discharge_cms': 'discharge'}
N_BOOT = 2000
N_PERM = 2000
MIN_FRAC = 0.5
# van Calcar river -> name of the same river in the V2 match table (Meijer S3 sites)
VC_V2 = {'Chao Phraya': 'Chao Phraya', 'Seine': 'Seine', 'Rhone': 'Rhone', 'Tiber': 'Tiber', 'Rhine': 'Rhine',
         'Pesanggrahan': 'Cengkareng', 'Saigon': 'Saigon', 'Kuantan': 'Kuantan', 'Ciliwung': 'Ciliwung', 'Pahang': 'Pahang'}


def outfall_predictors():
    rk = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv', index_col='outfall_idx')
    lb = v3_other_models.lebreton_by_outlet()

    def f(idx):
        ids = [int(float(i)) for i in str(idx).split(';')]
        reaches = list(set(rk.loc[ids, 'HYRIV_ID']))
        k = lb.index.intersection(reaches)
        return dict(meijer=rk.loc[ids, 'meijer_ton_yr'].sum(), lebreton=lb.loc[k, 'leb_mid'].sum() if len(k) else np.nan,
                    upland_km2=rk.loc[ids, 'upland_km2'].max(), discharge_cms=rk.loc[ids, 'discharge_cms'].sum())
    return f


def database_rows(q, min_frac, rule=None):
    q = v3_revalidate.visibility(q, rule)  # opt-in Workstream E correction (env V3_VISIBILITY); default none
    k = q[(q.meijer_ton_yr > 0) & (q.variant_role == 'primary') & q.outfall_idx.notna()].copy()
    k = k[k.upstream_area_frac.fillna(1) >= min_frac]
    k['obs'] = np.where(k.quantity == 'items', pd.to_numeric(k.value, errors='coerce'), k.plastic_t_yr_ann)
    k = k[k.obs > 0]
    k['ly'] = np.log10(k.obs)
    g = k.groupby(['campaign_id', 'outfall_idx']).agg(river=('river', 'first'), country=('country', 'first'),
                                                     method_class=('method_class', 'first'), quantity=('quantity', 'first'),
                                                     ly=('ly', 'mean'), n_obs=('obs_id', 'size'),
                                                     lower_bound=('capture_device_lower_bound', lambda s: (s == 'y').any())).reset_index()
    return g


def vancalcar_rows(q, base):
    """van Calcar rivers linked via the V2 matches, without those whose outfall `base` already has for this campaign"""
    v2 = pd.read_csv(ROOT / 'data/processed/v2/observed_flux_matched_v2.csv').dropna(subset=['outfall_idx']).set_index('name')
    vc = q[q.campaign_id == 'vancalcar2019'].copy()
    vc['dist_km'] = vc.site_name.str.extract(r'([\d.]+) km from mouth', expand=False).astype(float)
    vc = vc[vc.river.isin(VC_V2)].sort_values('dist_km').groupby('river').head(1)
    vc['outfall_idx'] = [str(int(v2.loc[VC_V2[r], 'outfall_idx'])) for r in vc.river]
    have = {int(float(i)) for s in base[base.campaign_id == 'vancalcar2019'].outfall_idx for i in str(s).split(';')}
    vc = vc[~vc.outfall_idx.astype(int).isin(have)]
    return pd.DataFrame(dict(campaign_id='vancalcar2019', outfall_idx=vc.outfall_idx, river=vc.river, country=vc.country,
                             method_class=vc.method_class, quantity='items', ly=np.log10(pd.to_numeric(vc.value)),
                             n_obs=1, lower_bound=False))


RIMMEL_X = ROOT / 'data/raw/v3/manual/rimmel2021/MOESM3_ESM.xlsx'
VC_UNSURE = {'Ciliwung', 'Pesanggrahan', 'Seine', 'Saigon'}


def norm(name):
    import unicodedata
    n = unicodedata.normalize('NFKD', str(name)).encode('ascii', 'ignore').decode().lower()
    n = n.split(' (')[0].replace('drini a', 'drini').replace('drini b', 'drini').replace('valadares', 'valaderes')
    return n.strip()


def rimmel_raw_rows(q, per_track):
    s = pd.read_excel(RIMMEL_X, sheet_name='S. Data 2_MonitoringSessions')
    s['flux'] = s['Litter flux (Items h-1)'] * ((s['Observation Track Width'] / s['River Width']) if per_track else 1.0)
    s['key'] = s['River name'].map(norm)
    f = s.groupby('key').flux.mean()
    r = q[(q.campaign_id == 'rimmel2016_17') & (q.variant_role == 'primary')].copy()
    r['key'] = r.river.map(norm)
    r = r[r.key.isin(f.index) & (f.reindex(r.key).values > 0)]
    return pd.DataFrame(dict(campaign_id='rimmel2016_17', outfall_idx=r.outfall_idx, river=r.river, country=r.country,
                             method_class=r.method_class, quantity='items', ly=np.log10(f.loc[r.key].values), n_obs=1,
                             lower_bound=False))


def pairs(d):
    """all within-campaign pairs of distinct outfalls: (campaign, i, j)"""
    out = []
    for c, g in d.groupby('campaign_id'):
        idx = list(g.index)
        out += [(c, i, j) for i, j in combinations(idx, 2)]
    return out


def concord(d, P, col, ly=None):
    ly = d.ly if ly is None else ly
    a = np.sign(ly.loc[P[:, 0]].values - ly.loc[P[:, 1]].values)
    b = np.sign(d[col].loc[P[:, 0]].values - d[col].loc[P[:, 1]].values)
    ok = (a != 0) & (b != 0) & np.isfinite(b)
    return (a[ok] == b[ok]).sum(), (a[ok] != b[ok]).sum()


def pooled(d, label, rng):
    d = d[d.groupby('campaign_id').outfall_idx.transform('nunique') >= 3].reset_index(drop=True)
    pr = pairs(d)
    if not pr:
        return []
    P = np.array([(i, j) for _, i, j in pr])
    camp = np.array([c for c, _, _ in pr])
    rows = []
    base = {}
    for col in PRED:
        c, dd = concord(d, P, col)
        base[col] = c / (c + dd)
    # bootstrap: resample outfalls within campaigns, recompute C on the induced pairs
    boot = {col: [] for col in PRED}
    groups = [g.index.values for _, g in d.groupby('campaign_id')]
    for _ in range(N_BOOT):
        idx = np.concatenate([rng.choice(g, len(g), replace=True) for g in groups])
        b = d.loc[idx].reset_index(drop=True)
        bp = np.array([(i, j) for _, i, j in pairs(b)])
        for col in PRED:
            c, dd = concord(b, bp, col)
            boot[col].append(c / (c + dd) if c + dd else np.nan)
    # permutation within campaigns
    perm = {col: 0 for col in PRED}
    for _ in range(N_PERM):
        ly = d.ly.copy()
        for g in groups:
            ly.loc[g] = rng.permutation(ly.loc[g].values)
        for col in PRED:
            c, dd = concord(d, P, col, ly)
            perm[col] += (c / (c + dd)) >= base[col]
    camp_mean = {col: np.nanmean([concord(g.reset_index(drop=True), np.array([(i, j) for _, i, j in pairs(g.reset_index(drop=True))]), col)[0] /
                                  max(1, sum(concord(g.reset_index(drop=True), np.array([(i, j) for _, i, j in pairs(g.reset_index(drop=True))]), col)))
                                  for _, g in d.groupby('campaign_id')]) for col in PRED}
    for col in PRED:
        bs = np.array(boot[col])
        rows.append(dict(set=label, predictor=LABEL[col], n_campaigns=d.campaign_id.nunique(), n_outfalls=len(d), n_pairs=len(P),
                         concordance=base[col], ci_lo=np.nanpercentile(bs, 2.5), ci_hi=np.nanpercentile(bs, 97.5),
                         p_perm=(perm[col] + 1) / (N_PERM + 1), campaign_mean_concordance=camp_mean[col]))
    # paired differences vs Meijer
    for col in ['lebreton', 'upland_km2', 'discharge_cms']:
        diff = np.array(boot['meijer']) - np.array(boot[col])
        rows.append(dict(set=label, predictor=f'Meijer minus {LABEL[col]}', n_campaigns=d.campaign_id.nunique(), n_outfalls=len(d),
                         n_pairs=len(P), concordance=base['meijer'] - base[col], ci_lo=np.nanpercentile(diff, 2.5),
                         ci_hi=np.nanpercentile(diff, 97.5)))
    return rows


def by_campaign(d, label):
    rows = []
    for c, g in d.groupby('campaign_id'):
        if g.outfall_idx.nunique() < 3:
            continue
        g = g.reset_index(drop=True)
        P = np.array([(i, j) for _, i, j in pairs(g)])
        r = dict(set=label, campaign_id=c, n_outfalls=len(g), method_class=','.join(sorted(g.method_class.unique())),
                 quantity=','.join(sorted(g.quantity.unique())), sd_obs_dex=g.ly.std(ddof=1))
        for col in PRED:
            x = np.log10(g[col].where(g[col] > 0))
            r[f'rho_{col}'] = spearmanr(g.ly, x, nan_policy='omit').statistic
            cc, dd = concord(g, P, col)
            r[f'C_{col}'] = cc / (cc + dd) if cc + dd else np.nan
        rows.append(r)
    return rows


def main():
    rng = np.random.default_rng(20261209)
    q = pd.read_csv(REF / 'observations_qc.csv')
    f = outfall_predictors()
    sets = {}
    main_d = database_rows(q, MIN_FRAC)
    vc = vancalcar_rows(q, main_d)
    all_d = database_rows(q, 0.0)
    sets['main (mass campaigns)'] = main_d
    sets['main + van Calcar (items)'] = pd.concat([main_d, vc], ignore_index=True)
    sets['without capture devices'] = sets['main + van Calcar (items)'].query('method_class != "collection_surface"')
    sets['without RIMMEL'] = sets['main + van Calcar (items)'].query('campaign_id != "rimmel2016_17"')
    sets['all sites (any basin share)'] = pd.concat([all_d, vancalcar_rows(q, all_d)], ignore_index=True)
    base = sets['main + van Calcar (items)']
    no_rimmel = base[base.campaign_id != 'rimmel2016_17']
    sets['RIMMEL as raw counts (reported items/h)'] = pd.concat([no_rimmel, rimmel_raw_rows(q, False)], ignore_index=True)
    sets['RIMMEL as raw counts per observed track'] = pd.concat([no_rimmel, rimmel_raw_rows(q, True)], ignore_index=True)
    sets['van Calcar firm links only'] = base[~((base.campaign_id == 'vancalcar2019') & base.river.isin(VC_UNSURE))]
    sets['main, without RIMMEL'] = main_d.query('campaign_id != "rimmel2016_17"')
    for label, d in sets.items():
        n = [(c, int(float(i))) for c, s in zip(d.campaign_id, d.outfall_idx) for i in str(s).split(';')]
        assert len(n) == len(set(n)), f'outfall counted twice within a campaign in set {label!r}'
    allp, allc, units = [], [], []
    for label, d in sets.items():
        d = d.reset_index(drop=True)
        pv = pd.DataFrame([f(i) for i in d.outfall_idx])
        d = pd.concat([d, pv], axis=1)
        allp += pooled(d, label, rng)
        allc += by_campaign(d, label)
        units.append(d.assign(set=label))
    p = pd.DataFrame(allp)
    c = pd.DataFrame(allc)
    p.to_csv(vis_out(REF / 'ranktest_pooled.csv'), index=False, float_format='%.4g')
    c.to_csv(vis_out(REF / 'ranktest_by_campaign.csv'), index=False, float_format='%.3g')
    pd.concat(units).to_csv(vis_out(REF / 'ranktest_units.csv'), index=False, float_format='%.5g')
    with pd.option_context('display.width', 250, 'display.max_rows', 200):
        print(p.to_string(index=False))
        print()
        print(c[c.campaign_id.isin(['rimmel2016_17', 'vancalcar2019'])].to_string(index=False))


if __name__ == '__main__':
    main()
