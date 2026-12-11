"""Merge agent reference rows into item_mass_reference.csv and flag the primary set (prereg addendum A1)."""
import csv, glob, math, re, os
D = '/mnt/project-files/v3_conversion/workstreamB/'
rows = []
for f in sorted(glob.glob(D + 'agents/*_reference.csv')):
    agent = os.path.basename(f).split('_')[0]
    for x in csv.DictReader(open(f, encoding='utf-8-sig')):
        x['agent'] = agent
        rows.append(x)

PRIMARY = {  # ref_id -> (study, cutoff_cm or None, HIC)
 'EU01': ('gnann2026', 3.8, 1),
 'EU03': ('rotterdam_pool', 2.5, 1), 'EU04': ('rotterdam_pool', 5, 1), 'EU08': ('rotterdam_pool', 2, 1),
 'EU09': ('ruiz2022', 6, 1),
 'afam_011': ('maclean2023', 1, 0), 'afam_013': ('maclean2023', 1, 0), 'afam_015': ('maclean2023', 1, 0),
 'asia_001': ('vanemmerik2018', 4, 0),
 'asia_003': ('vanemmerik2019', 3.5, 0),
 'asia_006': ('cordova2019', 5, 0), 'asia_007': ('cordova2019', 5, 0), 'asia_008': ('cordova2019', 5, 0),
 'asia_014': ('cordova2021', 5, 0),
 'asia_015': ('cordova2022', 5, 0), 'asia_016': ('cordova2022', 5, 0), 'asia_017': ('cordova2022', 5, 0), 'asia_018': ('cordova2022', 5, 0),
 'asia_024': ('manomaivibool2020', None, 0),
 'asia_029': ('limpiteeprakan2020', None, 0), 'asia_030': ('limpiteeprakan2020', None, 0),
 'asia_031': ('minh2020', None, 0),
 'asia_036': ('thanh2025', 1, 0), 'asia_037': ('thanh2025', 1, 0), 'sweep_024': ('thanh2025', 1, 0), 'sweep_025': ('thanh2025', 1, 0),
 'sweep_034': ('aseano2022', 2.5, 0), 'sweep_035': ('aseano2022', 2.5, 0),
 'sweep_038': ('rahma2022', 2.5, 0), 'sweep_039': ('rahma2022', 2.5, 0),
}
EXCL = {'weideman2020': 'a stormwater pipe', 'martinez2023': 'a street catchpit', 'moore2011': 'b/c cut-off<0.5, density ratios',
        'cordova2023': 'b mesh 4 mm', 'goncalves2020': 'c density ratio', 'vandenhaak2019': 'd unit inconsistent',
        'segura2021': 'e beverage containers only'}
SENS_ALL = {'doll2023', 'ddoe2011nashrun', 'chansomphou2020', 'EU09_ALL', 'EU08_ALL', 'EU02'}

def fnum(s):
    try: return float(s)
    except: return float('nan')

out = []
for x in rows:
    rid = x['ref_id']; sk = x['study_key']
    m = fnum(x['mean_g_item'])
    if math.isnan(m) and fnum(x['n_items']) > 0: m = fnum(x['total_mass_g']) / fnum(x['n_items'])
    if rid in PRIMARY:
        st, cut, hic = PRIMARY[rid]; cls = 'primary'; why = ''
    else:
        st, cut, hic = sk, None, None
        if x.get('derived', 'n') == 'y': cls, why = 'excluded', 'derived (borrowed mass)'
        elif sk in EXCL: cls, why = 'excluded', 'QC ' + EXCL[sk]
        elif x['layer'] == 'bank': cls, why = 'sens_bank', 'bank/beach (S2)'
        elif x['layer'] == 'depth' or x['method'] == 'depth_net': cls, why = 'depth', 'depth layer (for E)'
        elif x['material'] != 'plastic' and math.isnan(m): cls, why = 'share_only', 'plastic share only (sub-rule P)'
        elif x['material'] != 'plastic': cls, why = 'sens_all_litter', 'all litter (sensitivity)'
        elif rid in ('asia_002', 'asia_004', 'asia_005', 'asia_009', 'afam_018', 'afam_022'): cls, why = 'excluded', 'QC c/f duplicate, aggregate or not same items'
        else: cls, why = 'excluded', 'QC other (see log)'
    x.update({'study': st, 'cutoff_used_cm': '' if cut is None else cut, 'HIC': '' if hic is None else hic,
              'mean_g_used': '' if math.isnan(m) else round(m, 4), 'class': cls, 'qc_reason': why})
    out.append(x)
cols = ['ref_id','agent','class','qc_reason','study','cutoff_used_cm','HIC','mean_g_used'] + [c for c in rows[0].keys() if c not in ('agent',)]
with open(D + 'item_mass_reference.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(out)
import collections
print(collections.Counter(x['class'] for x in out))
for x in out:
    if x['class'] not in ('primary',) and x['class'] != 'excluded': pass
print('primary studies', len({x['study'] for x in out if x['class']=='primary'}))
for x in out:
    if x['class']=='excluded': print('EXCL', x['ref_id'], x['study_key'], x['qc_reason'])
