"""Figure for the V3 along-river test (working copy): results/figures/v3/fig8_along_river.png"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
INK, MUTED, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
BLUE, ORANGE, GREEN, GOLD = '#257de0', '#f47230', '#00b894', '#f2a600'
DELTA = {'kuizenga2023_nijmegen', 'kuizenga2023_gorinchem', 'kuizenga2023_rotterdam', 'kuizenga2023_spijkenisse'}


def style(ax, gridaxis='both'):
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    for sp in ('left', 'bottom'):
        ax.spines[sp].set_color(AXIS)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(axis=gridaxis, color=GRID, lw=.6)
    ax.set_axisbelow(True)


s = pd.read_csv(REF / 'alongriver_sites.csv')
c = pd.read_csv(REF / 'alongriver_curve.csv')
f = pd.read_csv(REF / 'alongriver_fit.csv')
fig, (a, b, d) = plt.subplots(1, 3, figsize=(12.6, 3.9), gridspec_kw=dict(width_ratios=[1.25, 1, 1], wspace=.32))

# a: Rhine profile
r = s[(s.campaign_id == 'kuizenga2023_rhine') & ~s.obs_id.isin(DELTA) & (s.obs_id != 'kuizenga2023_mosel')].sort_values('site_dist_to_mouth_km', ascending=False)
x = r.site_dist_to_mouth_km.values
for col, lab, color, ls in (('F_none', 'no retention', MUTED, '--'), ('F_meijer', 'Meijer (1 % per km)', BLUE, '-')):
    scale = 10 ** np.mean(np.log10(r.obs) - np.log10(r[col]))
    a.plot(x, r[col] * scale, ls, color=color, lw=1.6, label=lab + ', scaled')
a.plot(x, r.obs, 'o', color=INK, ms=6, mec='white', mew=1, label='measured (Kuizenga 2023, items/h)', zorder=3)
mo = s[s.obs_id == 'kuizenga2023_mosel']
a.plot(mo.site_dist_to_mouth_km, mo.obs, 'D', color=INK, mfc='white', ms=5, label='Moselle (tributary)', zorder=3)
for name, lab in (('kuizenga2023_tamins', 'Tamins'), ('kuizenga2023_konstanz', 'Konstanz'), ('kuizenga2023_mainz', 'Mainz'), ('kuizenga2023_emmerich', 'Emmerich')):
    q = s[s.obs_id == name].iloc[0]
    a.annotate(lab, (q.site_dist_to_mouth_km, q.obs), textcoords='offset points', xytext=(0, 7), ha='center', fontsize=7, color=MUTED)
a.axvspan(1051, 1100, color=GRID, lw=0)
a.text(1075, 1300, 'Lake\nConstance', ha='center', va='top', fontsize=6.5, color=MUTED)
a.set_yscale('log'); a.set_xlim(1230, 130); a.set_ylim(1.2, 2000)
a.set_xlabel('distance to the sea along the river (km)', color=MUTED, fontsize=8.5)
a.set_ylabel('floating plastic (items/h)', color=MUTED, fontsize=8.5)
a.set_title('a  Rhine, one-week snapshot (delta excluded)', loc='left', color=INK, fontsize=9.5)
a.legend(frameon=False, fontsize=7, loc='lower right', labelcolor=INK)
style(a)

# b: misfit vs retention length
for sub, color, lab in (('all main pairs', INK, 'all 23 pairs'), ('without the Meuse flood pairs', BLUE, 'without the Meuse flood (21)')):
    k = c[(c.proxy == 'light') & (c.subset == sub)]
    kk = k[k.k_per_km > 0]
    b.plot(1 / kk.k_per_km, kk.rms_dex, color=color, lw=1.6, label=lab)
    b.plot(2e4, k[k.k_per_km == 0].rms_dex.iloc[0], 'o', color=color, ms=6, mec='white', mew=1)
b.axvline(1 / -np.log(0.99), color=BLUE, ls=':', lw=1)
b.text(1 / -np.log(0.99) * 1.08, .62, 'Meijer\n~100 km', color=BLUE, fontsize=7, va='top')
b.text(2e4, .52, 'no\nretention', color=MUTED, fontsize=7, ha='center', va='bottom')
b.set_xscale('log'); b.set_xlim(3, 4e4); b.set_ylim(.25, .65)
b.set_xlabel('retention e-folding length (km)', color=MUTED, fontsize=8.5)
b.set_ylabel('misfit of downstream ratios (RMS, dex)', color=MUTED, fontsize=8.5)
b.set_title('b  Which retention length fits?', loc='left', color=INK, fontsize=9.5)
b.legend(frameon=False, fontsize=7, loc='lower left', labelcolor=INK)
style(b)

# c: other rivers, change relative to the most upstream site
series = [('procop2024_danube_ro', 'all', BLUE, 'o', '-', 'Danube, Romania (t/yr)'),
          ('pessenlehner2024_danube_at', 'all', BLUE, 's', '-', 'Danube, Austria (t/yr)'),
          ('vanemmerik2023_meuseflood', 'base', ORANGE, 'D', '-', 'Meuse, normal flow'),
          ('vanemmerik2023_meuseflood', 'flood', ORANGE, 'D', '--', 'Meuse, July 2021 flood'),
          ('hurley2025_bago', 'all', GREEN, '^', '-', 'Bago, Myanmar')]
for camp, per, color, m, ls, lab in series:
    g = s[(s.campaign_id == camp) & (s.period == per)].sort_values('site_dist_to_mouth_km', ascending=False)
    x0 = g.site_dist_to_mouth_km.iloc[0]
    dx = x0 - g.site_dist_to_mouth_km
    d.plot(dx, np.log10(g.obs / g.obs.iloc[0]), ls, marker=m, color=color, ms=5.5, mec='white', mew=1, lw=1.5, label=lab)
    d.plot(dx, np.log10(g.F_meijer / g.F_meijer.iloc[0]), ':', color=color, lw=1)
d.axhline(0, color=AXIS, lw=.8)
d.set_xscale('symlog', linthresh=50); d.set_xlim(-2, 1200)
d.set_xlabel('distance travelled from the first site (km)', color=MUTED, fontsize=8.5)
d.set_ylabel('change from the first site (log10)', color=MUTED, fontsize=8.5)
d.set_title('c  Other rivers (dotted: Meijer expectation)', loc='left', color=INK, fontsize=9.5)
d.legend(frameon=False, fontsize=6.8, loc='upper center', bbox_to_anchor=(.5, -.2), ncol=2, labelcolor=INK)
style(d)
fig.suptitle('Does plastic decline downstream as Meijer et al. (2021) assume?  (V3 working copy)', x=.01, ha='left', color=INK, fontsize=10.5, y=1.03)
out = ROOT / 'results/figures/v3/fig8_along_river.png'
fig.savefig(out, dpi=220, bbox_inches='tight')
print(out)
