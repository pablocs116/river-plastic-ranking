"""Figure 7 of the V3 paper, from the rank tests on E0_mass_v2 units: results/figures/v3_paper/fig7_rank_tests.png"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
INK, MUTED, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
COL = {'Meijer 2021': '#257de0', 'Lebreton 2017': '#f47230', 'basin area': '#00b894', 'discharge': '#f2a600'}
MRK = {'Meijer 2021': 'o', 'Lebreton 2017': 's', 'basin area': 'D', 'discharge': '^'}
SETS = {'main (mass campaigns)': 'all campaigns', 'main, without RIMMEL': 'without RIMMEL',
        'without RIMMEL': 'without RIMMEL,\n+ van Calcar rivers\nlinked by name'}  # counts are added from the table
CAMP = {'rimmel2016_17': 'RIMMEL', 'vancalcar2019': 'van Calcar 2019', 'cleancurrents': 'Clean Currents devices',
        'cordova2019_jakarta': 'Jakarta nets', 'mani2026_threerivers': 'Mani 2026 cameras', 'pogojeva2023_ne_blacksea': 'Pogojeva 2023'}


def style(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.grid(axis='x', color=GRID, lw=.6)
    ax.set_axisbelow(True)


p = pd.read_csv(REF / 'ranktest_pooled_vis_E0_mass_v2.csv')
c = pd.read_csv(REF / 'ranktest_by_campaign_vis_E0_mass_v2.csv')
c = c[c.set == 'main (mass campaigns)']
assert set(c.campaign_id) == set(CAMP), 'campaigns in the table and in CAMP differ'
n = p.groupby('set')[['n_campaigns', 'n_pairs']].first()
SETS = {s: f'{lab}\n({n.n_campaigns[s]} campaigns, {n.n_pairs[s]} pairs)' for s, lab in SETS.items()}
fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 4.6), gridspec_kw=dict(width_ratios=[1, 1.15], wspace=.75))
preds = list(COL)
for k, (s, lab) in enumerate(SETS.items()):
    for j, pr in enumerate(preds):
        r = p[(p.set == s) & (p.predictor == pr)].iloc[0]
        y = k * 5 + j
        a.plot([r.ci_lo, r.ci_hi], [y, y], color=COL[pr], lw=2, solid_capstyle='round')
        a.plot(r.concordance, y, MRK[pr], color=COL[pr], ms=8, mec='white', mew=1.2, label=pr if k == 0 else None)
a.axvline(.5, color=MUTED, ls='--', lw=.8)
a.text(.5, -1.2, 'coin flip', color=MUTED, fontsize=7.5, ha='center')
a.set_yticks([1.5, 6.5, 11.5]); a.set_yticklabels(list(SETS.values()), fontsize=8, color=INK)
a.set_ylim(14, -1.8); a.set_xlim(.1, 1.0)
a.set_xlabel('share of river pairs ordered correctly (95% CI)', color=MUTED, fontsize=8.5)
a.set_title('a  Pairs within the same campaign', loc='left', color=INK, fontsize=9.5)
style(a)
a.legend(frameon=False, fontsize=7.5, loc='upper left', bbox_to_anchor=(-0.05, -0.2), ncol=4, columnspacing=1.0, handletextpad=.3, labelcolor=INK)

order = list(CAMP)
k = c.set_index('campaign_id')
ylab = [f"{CAMP[o]}{', items' if k.quantity[o] == 'items' else ''} ({k.n_outfalls[o]})" for o in order]
for i, cid in enumerate(order):
    r = c[c.campaign_id == cid].iloc[0]
    for j, (pr, col) in enumerate(zip(preds, ['rho_meijer', 'rho_lebreton', 'rho_upland_km2', 'rho_discharge_cms'])):
        b.plot(r[col], i + (j - 1.5) * .16, MRK[pr], color=COL[pr], ms=7, mec='white', mew=1)
b.axvline(0, color=MUTED, lw=.8)
b.set_yticks(range(len(order))); b.set_yticklabels(ylab, fontsize=8, color=INK)
b.set_ylim(len(order) - .4, -.6); b.set_xlim(-1.05, 1.05)
b.set_xlabel('Spearman rank correlation with the measurement', color=MUTED, fontsize=8.5)
b.set_title('b  Each campaign', loc='left', color=INK, fontsize=9.5)
style(b)
out = ROOT / 'results/figures/v3_paper/fig7_rank_tests.png'
fig.savefig(out, dpi=220, bbox_inches='tight')
print(out)
