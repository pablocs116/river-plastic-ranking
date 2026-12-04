"""V2 Phase 3.1 / 3.3 -- income classification and WaW 3.0 year coverage.

3.1  v1 (notebook 08) multiplied Meijer emissions by 3/50 for a hard-coded list of
     high-income countries whose `mismanaged_pct` was 50 %. That 50 % is NOT a Meijer
     input: it is the fill value notebook 02 uses when WaW 3.0 has no treatment or
     collection data (`100 - collection.fillna(50)`). The fix therefore rescales
     Meijer's output by a ratio of our own placeholder. Here we compare, under the
     Phase 2 CV framework (baseline: log-log on E_plastic_only):
       a) no income adjustment (baseline)
       b) v1 fix with the hard-coded list
       c) v1 fix with the World Bank FY27 HIC list (data/reference/wb_income_class_FY27.csv)
       d) a fitted high-income offset (dummy) instead of a fixed x0.06

3.3  WaW 3.0 reports the MSW-generation year per country (no year for composition).
     Flag pre-2018 data and weight by Meijer emission share.

Outputs (results/v2/): phase3_income_cv.csv, phase3_waw_year_coverage.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.eval.cv import LogLog, evaluate  # noqa: E402
from src.v2.geo import outfall_admin  # noqa: E402
from src.v2.nb08_pipeline import HIGH_INCOME_V1, build_outfall_predictors  # noqa: E402
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'
INCOME = ROOT / 'data/reference/wb_income_class_FY27.csv'


def income_cv(P: pd.DataFrame) -> pd.DataFrame:
    wb = pd.read_csv(INCOME)
    hic = set(wb.loc[wb.income_group == 'HIC', 'iso3'])
    placeholder = P['mismanaged_pct'] == 50.0
    P = P.copy()
    P['E_hi_v1list'] = P['E_plastic_only'] * np.where(placeholder & P['country_iso'].isin(HIGH_INCOME_V1), 3 / 50, 1)
    P['E_hi_wb'] = P['E_plastic_only'] * np.where(placeholder & P['country_iso'].isin(hic), 3 / 50, 1)
    print(f'mismanaged_pct == 50 placeholder: {placeholder.sum():,} outfalls; '
          f'WB-HIC among them: {(placeholder & P["country_iso"].isin(hic)).sum():,} '
          f'(v1 list: {(placeholder & P["country_iso"].isin(HIGH_INCOME_V1)).sum():,})')
    d = load_obs(predictors=P, sum_cols=('E_hi_v1list', 'E_hi_wb'))
    d['hic'] = d['country'].isin(hic).astype(float)
    print(f'observations in WB-HIC countries: {int(d.hic.sum())}/{len(d)} '
          f'({", ".join(sorted(d.loc[d.hic == 1, "country"].unique()))})')
    models = [LogLog('E_plastic_only'), LogLog('E_hi_v1list'), LogLog('E_hi_wb'),
              LogLog('E_plastic_only', extra=['hic'])]
    out = []
    for name, dd in [('all', d), ('no_kuantan', d[d.name != 'Kuantan'])]:
        t = evaluate(models, dd, schemes=('insample', 'loo', 'loco'))
        t.insert(0, 'dataset', name)
        out.append(t)
    full = LogLog('E_plastic_only', extra=['hic']).fit(d)
    print(f'fitted HIC offset (all data): {full.coef_[2]:+.3f} dex '
          f'(= x{10 ** full.coef_[2]:.2f}; v1 imposed x0.06 = {np.log10(0.06):+.2f} dex)')
    return pd.concat(out, ignore_index=True)


def waw_years(P: pd.DataFrame) -> pd.DataFrame:
    x = pd.read_excel(ROOT / 'data/raw/worldbank_waste/what_a_waste_3.0_country.xlsx', sheet_name='Country dataset')
    x = x[x['Country code'] != 'iso3c']
    t = pd.DataFrame({'iso3': x['Country code'].values,
                      'country': x['Country name '].str.strip().values,
                      'msw_year': pd.to_numeric(x['MSW generation - year reported'], errors='coerce').values,
                      'plastic_pct_reported': pd.to_numeric(x['Composition - plastic (% weight MSW)'],
                                                            errors='coerce').notna().values})
    t['pre_2018'] = t['msw_year'] < 2018
    # Meijer emission share per country, using the NE-10m country assignment (Phase 3.2)
    adm = outfall_admin()
    share = (adm.groupby('iso3')['meijer_ton_yr'].sum() / adm['meijer_ton_yr'].sum()).rename('meijer_share')
    t = t.merge(share, left_on='iso3', right_index=True, how='outer')
    t['meijer_share'] = t['meijer_share'].fillna(0)
    t['in_waw'] = t['country'].notna()
    for c in ('pre_2018', 'plastic_pct_reported'):
        t[c] = t[c].fillna(False).astype(bool)
    return t.sort_values('meijer_share', ascending=False)


def main():
    pd.set_option('display.width', 220)
    P = build_outfall_predictors()
    RES.mkdir(parents=True, exist_ok=True)

    print('=== 3.1 income adjustment ===')
    cv = income_cv(P)
    cv.to_csv(RES / 'phase3_income_cv.csv', index=False)
    piv = cv[cv.scheme != 'insample'].pivot_table(index=['dataset', 'model', 'predictor'], columns='scheme',
                                                  values=['rmse', 'rmse_country_mean', 'spearman'])
    piv.columns = [f'{a}_{b}' for a, b in piv.columns]
    print(piv.round(3).to_string(), '\n')

    print('=== 3.3 WaW 3.0 year coverage ===')
    t = waw_years(P)
    t.to_csv(RES / 'phase3_waw_year_coverage.csv', index=False)
    w = t[t.in_waw]
    print(f'WaW countries: {len(w)}; MSW year reported: {w.msw_year.notna().sum()}; '
          f'pre-2018: {int(w.pre_2018.sum())}; plastic % reported: {int(w.plastic_pct_reported.sum())}')
    print(f'Meijer emission share in countries with pre-2018 MSW data: {w.loc[w.pre_2018, "meijer_share"].sum():.1%}')
    print(f'Meijer emission share in countries without reported plastic % (filled 12 %): '
          f'{w.loc[~w.plastic_pct_reported, "meijer_share"].sum():.1%}')
    print(f'Meijer emission share in countries absent from WaW: {t.loc[~t.in_waw, "meijer_share"].sum():.1%}')
    print('MSW year distribution:', w.msw_year.value_counts(bins=[1990, 2010, 2014, 2018, 2020, 2025]).sort_index().to_dict())
    print('\nTop-15 emitting countries:')
    print(t.head(15)[['iso3', 'country', 'msw_year', 'pre_2018', 'plastic_pct_reported', 'meijer_share']]
          .round(3).to_string(index=False))


if __name__ == '__main__':
    main()
