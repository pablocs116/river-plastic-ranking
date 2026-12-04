"""Meijer et al. (2021) Table S3: observed vs modelled river plastic emission.

Single source of truth for both v1 (`scripts/build_observed_flux_s3.py`) and
v2 matching.

UNITS (v2 finding, 2026-12-04). v1 assumed every S3 value is t/month and
multiplied the ANNUAL rows by 12. Location-based matching shows the ANNUAL
rows are already t/yr: their modelled values equal Meijer's own outfall
values to 3-4 significant figures (Chao Phraya 4027.0 vs 4027.33, Bangpakong
1335.0 vs 1334.8, Mae Klong 341 vs 341.16, Weser 19.0 vs 19.08, Eems 6.4 vs
6.39, Elbe 41.6 vs 41.66), and Japanese prefecture values match the sum of
the prefecture's outfalls (Tokyo 328.6 vs 305.9, Aichi 165.8 vs 171.2). The
MULTI series are genuinely monthly: mean*12 reproduces the outfall value for
the complete 12-month series (Rhone 9.5 vs 9.40, Llobregat 8.2 vs 8.11,
Jones Falls 17.2 vs 16.93). `annual_rows='t/month'` reproduces v1.

CONFIRMED against the supplement PDF (data/raw/meijer2021/aaz5803_sm.pdf, p.16-19):
the caption reads "emissions per month or per year in metric tons" and each row has
a Period column; all ANNUAL rows are Period = 'year'. All 136 PDF rows match the
values below exactly. Note: 'Motagua' combines a separate Jan row (with obs bounds)
and the 'Rio Motagua' May-Oct series (no bounds) -- possibly two campaigns.
"""
import pandas as pd

# (name, ISO3, observed t/month, modelled t/month) -- annual-mean rows
ANNUAL = [
    ('Eems','DEU',0.7,6.4),('Weser','DEU',2.2,19.0),('Elbe','DEU',145.7,41.6),
    ('Chao Phraya','THA',1425.0,4027.0),('Thachin','THA',361.0,728.0),
    ('Mae Klong','THA',173.0,341.0),('Bangpakong','THA',166.0,1335.0),
    ('Bang Taboon','THA',48.0,105.0),
    ('Aichi','JPN',40.4,165.8),('Akita','JPN',38.1,14.9),
    ('Aomori','JPN',26.3,10.6),('Chiba','JPN',31.2,75.7),
    ('Ehime','JPN',18.0,15.0),('Fukui','JPN',19.8,17.9),
    ('Fukuoka','JPN',35.1,46.2),('Fukushima','JPN',35.3,5.9),
    ('Hiroshima','JPN',24.0,37.8),('Hokkaido','JPN',91.6,36.5),
    ('Hyogo','JPN',28.8,85.5),('Ibaraki','JPN',23.5,36.9),
    ('Ishikawa','JPN',22.2,22.5),('Iwate','JPN',33.6,2.9),
    ('Kagawa','JPN',5.9,7.4),('Kagoshima','JPN',40.4,33.0),
    ('Kanagawa','JPN',31.6,268.9),('Kochi','JPN',23.1,17.7),
    ('Kumamoto','JPN',33.9,29.6),('Kyoto','JPN',16.3,3.6),
    ('Mie','JPN',26.5,53.8),('Miyagi','JPN',21.8,32.1),
    ('Miyazaki','JPN',35.5,25.2),('Nagasaki','JPN',16.0,16.1),
    ('Niigata','JPN',70.6,48.3),('Oita','JPN',21.2,10.6),
    ('Okayama','JPN',17.2,14.2),('Okinawa','JPN',11.2,9.1),
    ('Osaka','JPN',24.0,168.0),('Saga','JPN',12.1,22.7),
    ('Shimane','JPN',18.9,9.7),('Shizuoka','JPN',45.0,92.7),
    ('Tokushima','JPN',14.0,7.3),('Tokyo','JPN',36.0,328.6),
    ('Tottori','JPN',13.3,8.8),('Toyama','JPN',24.1,21.2),
    ('Wakayama','JPN',18.7,8.3),('Yamagata','JPN',32.7,9.5),
    ('Yamaguchi','JPN',20.8,12.5),
]

# name: (ISO3, observed monthly series, modelled monthly series)
MULTI = {
    'Motagua': ('GTM', [39.7,2.4,17.7,6.1,93.2,215.9,250.9], [12.3,8.7,22.1,29.2,31.4,36.4,35.7]),
    'Seine': ('FRA', [8.3,1.0], [1.5,0.2]),
    'Rhone': ('FRA', [0.9,1.1,1.5,0.7,2.2,0.7,0.8,0.4,0.4,0.1,0.4,0.5], [1.0,0.9,1.0,1.0,1.0,0.8,0.5,0.4,0.4,0.5,0.9,1.1]),
    'Tiber': ('ITA', [1.3,1.3,0.7,0.7,0.7,0.5,0.5,0.5,1.3,1.3,1.3,1.3], [1.3,1.6,1.8,1.3,1.5,0.8,0.3,0.2,0.3,0.4,1.2,1.5]),
    'Rhine': ('NLD', [2.4,0.8], [3.0,2.4]),
    'Cengkareng': ('IDN', [95.4,198.7], [68.0,60.0]),
    'Jones Falls': ('USA', [1.3,3.2,2.3,9.3,3.3,7.7,6.0,4.6,3.2,2.4,3.0,3.0], [1.6,1.9,2.5,2.7,1.7,1.1,0.6,0.5,0.9,1.1,1.0,1.6]),
    'Saigon': ('VNM', [302.1,165.2,161.9,67.7,45.7,167.7,249.9,218.8,421.5], [89.4,158.9,99.3,158.9,149.0,188.7,198.6,218.5,198.6]),
    'Llobregat': ('ESP', [0.2,0.3,0.7,0.2,0.4,0.1,0.1,0.1,0.1,0.1,0.1,0.1], [0.6,0.6,0.9,1.1,1.3,0.9,0.5,0.3,0.4,0.4,0.7,0.5]),
    'Besos': ('ESP', [0.1,0.0,0.1,0.1,0.1,0.1,0.1,0.1,0.1,0.1], [1.2,0.7,1.0,0.9,1.6,1.6,1.8,1.1,0.7,0.5]),
}

# single-month campaigns: (name, ISO3, observed t/month, modelled t/month)
SINGLE = [
    ('Pasig','PHL',85.0,544.0),('Tullahan','PHL',21.6,61.0),
    ('Meycuayan','PHL',392.0,160.0),('Kuantan','MYS',1.0,62.6),
    ('Ciliwung','IDN',308.0,205.0),('Pahang','MYS',10.7,65.0),
    ('Can Tho QT','VNM',29.4,12.1),('Can Tho RCK','VNM',1.8,0.3),
    ('Chao Phraya Nov','THA',97.0,147.7),
]


def load_s3_table(annual_rows: str = 't/yr') -> pd.DataFrame:
    """Return the 66 S3 observations with annualised obs/model (t/yr) and n_months.

    annual_rows: 't/yr' (v2, correct) or 't/month' (v1 legacy: ANNUAL rows x12).
    s3_group: 'annual' | 'monthly_series' | 'single_month'.
    """
    if annual_rows not in ('t/yr', 't/month'):
        raise ValueError(annual_rows)
    k = 1 if annual_rows == 't/yr' else 12
    rec = []
    for name, iso, o, m in ANNUAL:
        rec.append(dict(name=name, country=iso, obs_annual=o * k, model_annual=m * k,
                        n_months=12, s3_group='annual'))
    for name, (iso, o, m) in MULTI.items():
        n = len(o)
        rec.append(dict(name=name, country=iso, obs_annual=sum(o) * 12 / n,
                        model_annual=sum(m) * 12 / n, n_months=n, s3_group='monthly_series'))
    for name, iso, o, m in SINGLE:
        rec.append(dict(name=name, country=iso, obs_annual=o * 12, model_annual=m * 12,
                        n_months=1, s3_group='single_month'))
    return pd.DataFrame(rec)
