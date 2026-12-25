"""Redraw the V3 paper figures 1-6 from the current database and the primary-unit outputs (visibility rule E0_mass_v2).

Notebook 12 is the frozen v3.0.0 analysis and draws its figures from the uncorrected outputs. The paper draft
(docs/paper_v3_draft.md) uses the E0_mass_v2 unit definition, so this script reuses the figure code of
scripts/v3_make_notebook12.py unchanged, reads the *_vis_E0_mass_v2.csv tables instead, and writes to
results/figures/v3_paper/. Figure 7 comes from scripts/v3_rank_tests_figure.py. Run with the project venv after the four scripts were run with V3_VISIBILITY=E0_mass_v2.

    .river-env/bin/python scripts/v3_paper_figures.py
"""
import re
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import nbformat as nbf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RULE = 'E0_mass_v2'
TABLES = ['revalidation_summary', 'revalidation_units', 'redteam_paired', 'redteam_within_groups',
          'redteam_method_by_region', 'othermodels_summary', 'othermodels_units']
FIGS = ['fig2_', 'fig3_', 'fig4_', 'fig5_', 'fig6_']


def main():
    with tempfile.TemporaryDirectory() as td:
        nb_path = Path(td) / 'nb12.ipynb'
        sys.argv = ['v3_make_notebook12.py', str(nb_path)]
        exec(compile((ROOT / 'scripts/v3_make_notebook12.py').read_text(encoding='utf-8'), 'gen', 'exec'), {})
        cells = [c.source for c in nbf.read(nb_path, as_version=4).cells if c.cell_type == 'code']

    keep = [cells[0]]  # setup (style, colours, markers)
    keep += [c for c in cells if c.startswith("s = pd.read_csv(REF / 'revalidation_summary.csv')")]
    keep += [c for c in cells if c.startswith("u = pd.read_csv(REF / 'revalidation_units.csv')")]
    figs = [c for c in cells if any(f in c for f in FIGS) and 'savefig' in c and 'fig1_' not in c]
    q_cell = [c for c in cells if c.startswith("q = pd.read_csv(REF / 'observations_qc.csv')")]
    fig1 = [c for c in cells if 'fig1_observation_map' in c]
    lebreton = [c for c in cells if c.startswith('import v3_other_models')]
    keep += figs[:-1] + lebreton + figs[-1:]  # fig 6 needs the Lebreton tables
    keep += q_cell + fig1  # last: the map needs cartopy (and its Natural Earth download)
    src = '\n\n'.join(keep)

    src = src.replace("FIG = ROOT / 'results/figures/v3'", "FIG = ROOT / 'results/figures/v3_paper'")
    src = src.replace("ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()", f"ROOT = Path(r'{ROOT}')")
    for t in TABLES:
        src = src.replace(f"REF / '{t}.csv'", f"REF / '{t}_vis_{RULE}.csv'")
    # the Lebreton re-run belongs to notebook 12; here the committed tables are read
    src = re.sub(r"import v3_other_models\nif .*?\n    v3_other_models.main\(\)\n", '', src, flags=re.S)
    src = re.sub(r"\nom\[om.analysis == 'slope'\]\[.*?\]\]\n", '\n', src)
    # fig 5 title: state the fitted surface-counting factor instead of the v3.0.0 wording
    src = src.replace("ax.set_title('Surface counting reads ~5x low; capture methods outside Europe match Meijer', loc='left')",
                      "sc = r[r.term.str.startswith('surface counting')].estimate.iloc[0]\n"
                      "ax.set_title(f'Surface counting reads ~{10**-sc:.0f}x low; capture methods outside Europe match Meijer', loc='left')")
    src = src.replace('plt.show()', 'plt.close(fig)')
    src = src.replace("\ns[s.estimator == 'tobit'].drop(columns='estimator')", '')
    g = {'display': print}
    exec(compile(src, 'v3_paper_figures', 'exec'), g)
    for f in sorted((ROOT / 'results/figures/v3_paper').glob('*.png')):
        print('wrote', f.relative_to(ROOT))


if __name__ == '__main__':
    main()
