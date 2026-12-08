"""Generate notebooks/12_v3_revalidation.ipynb (run with the project venv)."""
import sys
import nbformat as nbf

out = sys.argv[1]
nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# 12 — V3 re-validation of Meijer et al. (2021) against the flux observation database

Frozen V3 L4 analysis. Input: the V3 database **v3.0.0** (`data/reference/v3/`, archived as
[10.5281/zenodo.24983625](https://doi.org/10.5281/zenodo.24983625)). This notebook

1. checks that the local database is byte-identical to the released package,
2. summarises the database,
3. re-runs the analysis scripts (`v3_revalidate.py`, `v3_revalidate2.py`, `v3_redteam.py`) so every number
   below comes from one run,
4. shows the result tables, and
5. draws the V3 figures into `results/figures/v3/`, and
6. repeats the test for Lebreton et al. (2017).

Model (per analysis unit = campaign x outfall set): `log10 obs = a + b log10 Meijer + e`,
`e ~ N(0, s^2 + sigma_obs^2)`, Tobit likelihood for lower bounds (capture devices, partial-width nets),
unit bootstrap for intervals. Details in `DEV_NOTES.md` ("V3 L4").
""")

code(r"""
import hashlib, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import cartopy.crs as ccrs, cartopy.feature as cfeature

ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(ROOT / 'scripts'))
REF = ROOT / 'data/reference/v3'
FIG = ROOT / 'results/figures/v3'; FIG.mkdir(parents=True, exist_ok=True)
warnings.filterwarnings('ignore', category=RuntimeWarning)
pd.set_option('display.width', 200, 'display.max_columns', 30)

# chart style: recessive axes, secondary ink for ticks and labels
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['Helvetica', 'Arial', 'DejaVu Sans'],
    'font.size': 8, 'axes.titlesize': 9, 'axes.labelsize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
    'legend.fontsize': 7, 'figure.dpi': 150, 'savefig.dpi': 300, 'savefig.bbox': 'tight',
    'axes.edgecolor': AXIS, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
    'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.5, 'axes.axisbelow': True,
    'legend.frameon': False, 'lines.linewidth': 2})

# measurement method -> 4 groups. Categorical slots 1-4 in fixed order (validated: CVD dE >= 11.8 light);
# contrast < 3:1 for slots 2-4, so every group also has its own marker shape and a legend.
GROUP = {'surface_visual': 'Surface counting', 'camera': 'Surface counting', 'surface_net': 'Surface net',
         'full_width_net': 'Full-width / multi-depth net', 'multi_depth': 'Full-width / multi-depth net',
         'collection_surface': 'Capture device', 'unknown': 'Unknown'}
ORDER = ['Surface counting', 'Surface net', 'Full-width / multi-depth net', 'Capture device', 'Unknown']
COL = dict(zip(ORDER, ['#257de0', '#f47230', '#00b894', '#f2a600', '#9c9c9c']))
MRK = dict(zip(ORDER, ['o', 's', 'D', '^', 'X']))
""")

md("## 1. The local database is the released v3.0.0")
code(r"""
pkg = ROOT / 'data/zenodo_v3/river-plastic-flux-observations-v3.0.0/MD5SUMS.txt'
if pkg.exists():
    sums = dict(reversed(l.split('  ')) for l in pkg.read_text().splitlines())
    chk = {f: hashlib.md5((REF / f).read_bytes()).hexdigest() == h for f, h in sums.items()
           if '/' not in f and f.endswith('.csv')}
    print(pd.Series(chk).rename('identical to v3.0.0').to_string())
    # the literature screening log keeps growing after a release; it does not feed the analysis
    LOGS = {'lit_candidates.csv', 'manual_findings.csv'}
    bad = [f for f, ok in chk.items() if not ok and f not in LOGS]
    assert not bad, f'database tables differ from the released v3.0.0 package: {bad}'
    print('\nanalysis inputs identical to v3.0.0; updated since release (logs only):', [f for f, ok in chk.items() if not ok])
else:
    print('Release package not found locally (data/zenodo_v3 is gitignored): download it from Zenodo to check.')
""")

md("## 2. Database summary")
code(r"""
q = pd.read_csv(REF / 'observations_qc.csv')
q['group'] = q.method_class.map(GROUP)
y = q[q.model_test == 'y']
print(f'{len(q)} observations, {q.source_key.nunique()} sources, {q.river.nunique()} rivers, {q.country.nunique()} countries')
print(f'model test: {len(y)} observations, {y.analysis_unit.nunique()} units, {y.river.nunique()} rivers, {y.country.nunique()} countries\n')
pd.crosstab(q.group, q.tier, margins=True).reindex(ORDER + ['All'])
""")

md("## 3. Re-run the analysis (about 5–10 min: bootstraps)")
code(r"""
import v3_revalidate, v3_revalidate2, v3_redteam
from contextlib import redirect_stdout
import io
log = io.StringIO()
with redirect_stdout(log):
    v3_revalidate.main(); v3_revalidate2.main()
    v3_redteam.main(); v3_redteam.within_groups(); v3_redteam.method_by_region()
print(f'done ({len(log.getvalue().splitlines())} log lines); outputs in data/reference/v3/revalidation_*.csv, redteam_*.csv')
""")

md("""
## 4. Results

**4.1 Pooled fit.** Slope near 1, offset about −0.7 dex at slope 1, scatter about 0.7 dex. The pooled
slope joins groups with different method offsets, so on its own it does not say Meijer is unbiased (4.3–4.4).
""")
code(r"""
s = pd.read_csv(REF / 'revalidation_summary.csv')
s[s.estimator == 'tobit'].drop(columns='estimator')
""")
md("**4.2 Method offsets** (common slope, and slope fixed at 1).")
code(r"""
m = pd.read_csv(REF / 'revalidation_methods.csv')
m[m.model.str.startswith('method offsets')]
""")
md("""
**4.3 Within-group slopes vs attenuation.** If Meijer were unbiased but noisy (sigma_u dex per river), the
expected slope inside a group is `1 − sigma_u² / var(log E)`. Observed slopes of 0.5–0.7 match sigma_u ≈ 0.5–0.65 dex,
i.e. per-river errors of about a factor of 4 (regression dilution, winner's curse at the top of the ranking).
""")
code("pd.read_csv(REF / 'redteam_within_groups.csv')")
md("**4.4 Same river, different methods.** Surface visual counts sit below net or trap estimates of the same river.")
code("pd.read_csv(REF / 'redteam_paired.csv')")
md("**4.5 Method x region at slope 1**, and the counterfactual that adds the paired contrast back to visual units.")
code("display(pd.read_csv(REF / 'redteam_method_by_region.csv')); pd.read_csv(REF / 'redteam_counterfactual.csv')")
md("**4.6 Leave one campaign out** (stability of the pooled slope).")
code("pd.read_csv(REF / 'revalidation_loco.csv')")

md("## 5. Figures")
code(r"""
u = pd.read_csv(REF / 'revalidation_units.csv')
u['group'] = u.method_class.map(GROUP)
pooled = s[(s.subset == 'all') & (s.estimator == 'tobit')].iloc[0]

def legend_handles(groups, filled=True):
    return [Line2D([], [], ls='', marker=MRK[g], ms=6, mfc=COL[g] if filled else 'none', mec=COL[g], label=g)
            for g in groups]
""")

md("### Figure 1 — Where the observations are")
code(r"""
from fnmatch import fnmatch
# multi-site observations (several outlets or devices) have their coordinates in multi_sites.csv
ms = pd.read_csv(REF / 'multi_sites.csv')
sub = [dict(r._asdict(), site_lat=m.site_lat, site_lon=m.site_lon)
       for r in q[q.site_lat.isna()].itertuples(index=False) for m in ms.itertuples() if fnmatch(r.obs_id, m.obs_pattern)]
o = pd.concat([q.dropna(subset=['site_lat', 'site_lon']), pd.DataFrame(sub)], ignore_index=True)
n_nocoord = q.obs_id.nunique() - o.obs_id.nunique()
o = o.drop_duplicates(['site_lat', 'site_lon', 'group'])
fig = plt.figure(figsize=(7.2, 3.6)); ax = fig.add_subplot(projection=ccrs.Robinson())
ax.add_feature(cfeature.LAND, facecolor='#f0f0f0', edgecolor='none'); ax.coastlines(lw=.3, color='#c2c2c2')
ax.set_extent([-180, 180, -58, 75], crs=ccrs.PlateCarree()); ax.spines['geo'].set_edgecolor(AXIS)
for g in ORDER:
    k = o[o.group == g]
    if k.empty: continue
    t = k.model_test == 'y'
    for sel, filled in ((~t, False), (t, True)):
        ax.scatter(k.site_lon[sel], k.site_lat[sel], transform=ccrs.PlateCarree(), marker=MRK[g], s=22,
                   facecolors=COL[g] if filled else 'white', edgecolors=COL[g] if filled else COL[g],
                   linewidths=1.0, zorder=3)
h = legend_handles([g for g in ORDER if (o.group == g).any()])
h += [Line2D([], [], ls='', marker='o', ms=6, mfc='#666666', mec='#666666', label='in model test'),
      Line2D([], [], ls='', marker='o', ms=6, mfc='white', mec='#666666', label='context only')]
ax.legend(handles=h, loc='lower left', ncol=2, bbox_to_anchor=(0, -0.28))
ax.set_title(f'V3 database: {len(q)} observations by measurement method ({n_nocoord} without coordinates not shown)', loc='left')
fig.savefig(FIG / 'fig1_observation_map.png'); plt.show()
""")

md("""
### Figure 2 — Observed vs Meijer, by method
Each point is one analysis unit. Hollow markers with an arrow are lower bounds (device catches, partial-width
nets). Dashed: 1:1. Solid: pooled Tobit fit.
""")
code(r"""
fig, ax = plt.subplots(figsize=(4.2, 4.0))
lim = np.array([-2.3, 4.3])
ax.plot(lim, lim, ls='--', lw=1, color=AXIS, zorder=1)
ax.plot(lim, pooled.intercept + pooled.slope * lim, color=INK, lw=1.5, zorder=2)
for g in ORDER:
    k = u[u.group == g]
    if k.empty: continue
    x, yy = np.log10(k.meijer_t_yr), np.log10(k.obs_t_yr)
    c = k.censored.astype(bool)
    ax.errorbar(x[~c], yy[~c], yerr=k.sigma_dex[~c], fmt='none', ecolor=COL[g], elinewidth=.6, alpha=.5, zorder=2)
    ax.scatter(x[~c], yy[~c], marker=MRK[g], s=34, c=COL[g], edgecolors='white', linewidths=.8, zorder=3)
    ax.scatter(x[c], yy[c], marker=MRK[g], s=34, facecolors='white', edgecolors=COL[g], linewidths=1.2, zorder=3)
    for xi, yi in zip(x[c], yy[c]):
        ax.annotate('', xy=(xi, yi + .45), xytext=(xi, yi + .08), arrowprops=dict(arrowstyle='->', color=COL[g], lw=1))
ax.set(xlim=lim, ylim=lim, xlabel='Meijer et al. (2021) emission, log10 t/yr', ylabel='Observed plastic flux, log10 t/yr')
ax.text(lim[1] - .1, lim[1] - .35, '1:1', color=INK2, ha='right', fontsize=7)
ax.text(lim[1] - .1, lim[0] + .25,
        f'solid: pooled fit, slope {pooled.slope:.2f} [{pooled.slope_ci_lo:.2f}, {pooled.slope_ci_hi:.2f}]', color=INK, ha='right', fontsize=7)
h = legend_handles([g for g in ORDER if (u.group == g).any()])
h.append(Line2D([], [], ls='', marker='o', ms=6, mfc='white', mec='#666666', label='lower bound'))
ax.legend(handles=h, loc='upper left')
ax.set_title(f'{len(u)} analysis units, {u.river.nunique()} rivers', loc='left')
fig.savefig(FIG / 'fig2_observed_vs_meijer.png'); plt.show()
""")

md("""
### Figure 3 — Same river, different methods
Observed / Meijer for every observation of the three rivers measured by more than one method. Filled: the
unit's primary value; hollow: variants or upstream sites. The spread of hollow Rhine triangles is Gnann et al.
(2026)'s alternative extrapolations of the same trap data (from trap catch only up to whole-river estimates).
""")
code(r"""
p = pd.read_csv(REF / 'redteam_paired.csv'); p['group'] = p.method_class.map(GROUP)
has_count = p.groupby('river').group.agg(lambda g: (g == 'Surface counting').any() and (g != 'Surface counting').any())
p = p[p.river.map(has_count)]
rivers = list(dict.fromkeys(p.river))
fig, ax = plt.subplots(figsize=(5.4, 2.4))
for i, r in enumerate(rivers):
    k = p[p.river == r]
    for j, row in enumerate(k.itertuples()):
        prim = row.variant_role == 'primary'
        yy = i + (j - (len(k) - 1) / 2) * 0.09
        ax.scatter(row.log_obs_over_meijer, yy, marker=MRK[row.group], s=40, zorder=3,
                   facecolors=COL[row.group] if prim else 'white', edgecolors=COL[row.group], linewidths=1.2)
ax.axvline(0, color=AXIS, lw=1, ls='--')
ax.set_yticks(range(len(rivers)), rivers); ax.invert_yaxis(); ax.grid(axis='y', visible=False)
ax.set_xlabel('log10 (observed / Meijer)'); ax.text(0.03, len(rivers) - 0.62, '= Meijer', color=INK2, fontsize=7)
h = legend_handles([g for g in ORDER if (p.group == g).any()])
h.append(Line2D([], [], ls='', marker='o', ms=6, mfc='white', mec='#666666', label='variant / upstream site'))
ax.legend(handles=h, loc='upper left', bbox_to_anchor=(1.01, 1))
ax.set_title('Surface counts sit below nets and traps on the same river', loc='left')
fig.savefig(FIG / 'fig3_same_river_methods.png'); plt.show()
""")

md("""
### Figure 4 — Within-group slopes vs what noise in Meijer would produce
Observed slope (95 % bootstrap interval) in groups of comparable data, and the slope expected if Meijer were
unbiased but noisy by 0.4 or 0.6 dex per river. Inside comparable data the observed slopes sit where ~0.5–0.65 dex
of noise puts them. *The pooled V3 slope is higher because it joins groups with different method offsets
(surface counts low at low Meijer values, capture methods at Meijer's level at high values).
""")
code(r"""
w = pd.read_csv(REF / 'redteam_within_groups.csv')
w = w[~w.group.str.contains('outside Europe')]  # 9 of 20 censored: slope not identified, interval spans 0-0.7
yy = np.arange(len(w))
fig, ax = plt.subplots(figsize=(5.4, 2.6))
ax.errorbar(w.slope, yy, xerr=[w.slope - w.ci_lo, w.ci_hi - w.slope], fmt='o', color=INK, ms=6, elinewidth=1.2,
            capsize=0, label='observed slope (95 % CI)', zorder=3)
ax.scatter(w.expected_if_unbiased_su04, yy, marker='|', s=160, color='#84b9f3', lw=2.5, label='expected, noise 0.4 dex', zorder=2)
ax.scatter(w.expected_if_unbiased_su06, yy, marker='|', s=160, color='#1757ac', lw=2.5, label='expected, noise 0.6 dex', zorder=2)
ax.axvline(1, color=AXIS, lw=1, ls='--')
LAB = {'V3 Europe (32/36 visual)': 'V3 Europe (mostly visual)', 'V3 surface_visual': 'V3 surface counting',
       'V3 all': 'V3 all units (pools method groups*)', 'V2 S3 (64)': 'V2 calibration set', 'V2 S3 without Japan': 'V2 without Japan'}
ax.set_yticks(yy, [f'{LAB.get(g, g)} (n={n})' for g, n in zip(w.group, w.n_units)]); ax.invert_yaxis(); ax.grid(axis='y', visible=False)
ax.set_xlabel('calibration slope (log observed on log Meijer)'); ax.set_xlim(0, 1.35)
h, l = ax.get_legend_handles_labels(); ax.legend(h[::-1], l[::-1], loc='upper left', bbox_to_anchor=(1.01, 1))
ax.set_title('Slopes below 1 match regression dilution from a noisy predictor', loc='left')
fig.savefig(FIG / 'fig4_slopes_vs_attenuation.png'); plt.show()
""")

md("""
### Figure 5 — Offsets at slope 1: method and region
Joint model at slope 1 (log observed − log Meijer): surface counting and Europe as offsets, capture methods
outside Europe as the reference level.
""")
code(r"""
r = pd.read_csv(REF / 'redteam_method_by_region.csv').iloc[::-1]
lab = {'offset: capture methods outside Europe': 'Capture methods outside Europe (level)',
       'surface counting (visual, camera)': 'Surface counting (added offset)', 'Europe': 'Europe (added offset)'}
fig, ax = plt.subplots(figsize=(5.0, 1.8))
yy = np.arange(len(r))
ax.errorbar(r.estimate, yy, xerr=[r.estimate - r.ci_lo, r.ci_hi - r.estimate], fmt='o', color=INK, ms=6, elinewidth=1.2, capsize=0)
for i, row in enumerate(r.itertuples()):
    ax.text(row.ci_hi + .05, i, f'{row.estimate:+.2f} dex (x{10**row.estimate:.2f})', va='center', fontsize=7, color=INK2)
ax.axvline(0, color=AXIS, lw=1, ls='--')
ax.set_yticks(yy, [lab.get(t, t) for t in r.term]); ax.grid(axis='y', visible=False)
ax.set_xlabel('offset, log10 (observed / Meijer) at slope 1'); ax.set_xlim(-1.4, 1.1)
ax.set_title('Surface counting reads ~5x low; capture methods outside Europe match Meijer', loc='left')
fig.savefig(FIG / 'fig5_method_region_offsets.png'); plt.show()
""")

md("""
## 7. Does the pattern repeat for another global model? Lebreton et al. (2017)

`scripts/v3_other_models.py`: Lebreton's 40,760 river mouths matched to HydroRIVERS outlets (distance + catchment
area agreement) and summed over the same outlet reaches as each unit's Meijer value; same Tobit fits on the same
units. Needs `data/raw/lebreton2017/` (figshare 10.6084/m9.figshare.4725541; not redistributed).
""")
code(r"""
import v3_other_models
if (ROOT / 'data/raw/lebreton2017/shp/PlasticRiverInputs.shp').exists():
    v3_other_models.main()
om = pd.read_csv(REF / 'othermodels_summary.csv'); ou = pd.read_csv(REF / 'othermodels_units.csv')
om[om.analysis == 'slope'][['model', 'group', 'n_units', 'n_censored', 'sd_logE', 'slope', 'ci_lo', 'ci_hi', 'implied_sigma_u']]
""")

md("""
### Figure 6 — Lebreton 2017 against the observations, and both models side by side
(a) Observed vs Lebreton 2017 per unit (as Figure 2). (b) Calibration slope of each model on the same units:
below 1 means the model spreads rivers further apart than the observations do.
""")
code(r"""
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.6, 3.6), gridspec_kw=dict(width_ratios=[1, 1.15], wspace=0.55))
ou['group'] = ou.method_class.map(GROUP)
v = ou[ou.lebreton_t_yr > 0]
lim = np.array([-4.3, 4.8])
fl = om[(om.model == 'Lebreton 2017') & (om.analysis == 'slope') & (om.group == 'all units')].iloc[0]
a1.plot(lim, lim, ls='--', lw=1, color=AXIS); a1.plot(lim, fl.intercept + fl.slope * lim, color=INK, lw=1.5)
for g in ORDER:
    k = v[v.group == g]
    if k.empty: continue
    x, yy, c = np.log10(k.lebreton_t_yr), np.log10(k.obs_t_yr), k.censored.astype(bool)
    a1.scatter(x[~c], yy[~c], marker=MRK[g], s=26, c=COL[g], edgecolors='white', linewidths=.6, zorder=3)
    a1.scatter(x[c], yy[c], marker=MRK[g], s=26, facecolors='white', edgecolors=COL[g], linewidths=1.1, zorder=3)
a1.set(xlim=lim, ylim=lim, xlabel='Lebreton et al. (2017) input, log10 t/yr', ylabel='Observed plastic flux, log10 t/yr')
a1.text(lim[1] - .1, lim[0] + .3, f'solid: fit, slope {fl.slope:.2f}', ha='right', fontsize=7)
a1.text(-3.4, -3.95, '1:1', color=INK2, fontsize=7)
h = legend_handles([g for g in ORDER if (v.group == g).any()])
a1.legend(handles=h, loc='upper left', fontsize=6)
a1.set_title(f'(a) Lebreton 2017, {len(v)} units', loc='left')

sl = om[(om.analysis == 'slope') & (om.group != 'outside Europe')]  # outside Europe: 9/20 censored, not identified
grp = list(dict.fromkeys(sl.group)); yy = np.arange(len(grp))
for dy, (mname, mk, fc) in zip((-0.12, 0.12), (('Meijer 2021', 'o', INK), ('Lebreton 2017', 's', 'white'))):
    k = sl[sl.model == mname].set_index('group').loc[grp]
    a2.errorbar(k.slope, yy + dy, xerr=[k.slope - k.ci_lo, k.ci_hi - k.slope], fmt='none', ecolor=INK, elinewidth=1.1)
    a2.scatter(k.slope, yy + dy, marker=mk, s=36, facecolors=fc, edgecolors=INK, linewidths=1.2, zorder=3, label=mname)
a2.axvline(1, color=AXIS, lw=1, ls='--')
a2.set_yticks(yy, [f'{g} (n={int(sl[sl.group == g].n_units.iloc[0])})' for g in grp]); a2.invert_yaxis(); a2.grid(axis='y', visible=False)
a2.set_xlim(0, 1.3); a2.set_ylim(len(grp) - 0.55, -0.45); a2.set_xlabel('calibration slope (95 % CI)')
a2.legend(loc='upper left', bbox_to_anchor=(0, -0.2), ncol=2); a2.set_title('(b) Calibration slope, same units', loc='left')
fig.savefig(FIG / 'fig6_lebreton_vs_meijer.png'); plt.show()
""")

md("""
## 6. Reading

- **Meijer's per-river values are noisy by about a factor of 4** (0.5–0.65 dex): within comparable data,
  slopes are 0.5–0.7, as regression dilution predicts. The top of a ranking built on such values is inflated.
- **Measurement method shifts fluxes by a similar factor.** Surface counts are ~5x lower than Meijer at
  slope 1 and below nets/traps on the same river (Saigon, Danube, Rhine). Capture methods outside Europe sit at
  Meijer's level; a Europe-specific offset is not established (interval touches 0).
- The pooled slope of ~1 comes from joining groups with different offsets; it is not evidence of an unbiased model.
- **The pattern repeats, stronger, for Lebreton et al. (2017)** (section 7): slopes 0.36–0.56 in every group and
  pooled; read as noise, ~1.2–1.3 dex per river. Both models spread rivers further apart than the observations do.
  Method offsets cannot be estimated with Lebreton (its slope is far from 1); the same-river contrasts do not depend
  on any model.
- Limits: 59 units; few weighed tropical fluxes; capture devices are lower bounds; Europe is dominated by one
  visual programme. Data requests for weighed tropical catches were sent 2026-12-08 (`docs/v3_data_requests.md`).
""")

nb['cells'] = C
nb.metadata['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
nbf.write(nb, out)
print('wrote', out)
