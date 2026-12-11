"""Apply the frozen B rule (B1 + sub-rule P) to the V3 item rows, and the item-mass swap for Stibora rows (secondary)."""
import csv, json, math
D = '/mnt/project-files/v3_conversion/workstreamB/'
R = json.load(open(D + 'B_fit_primary_v2.json')); P = json.load(open(D + 'B_subruleP.json'))
mu = R['B1']['coef'][0]; sd = math.sqrt(R['B1']['tau'] ** 2 + R['B1']['se'][0] ** 2)
b2 = R['B2']['coef']; b2sd = math.sqrt(R['B2']['tau'] ** 2 + R['B2']['se'][0] ** 2)  # approx for sensitivity
inv = lambda z: 1 / (1 + math.exp(-z))
REPORTED_P = {'kuizenga2023': 0.84, 'pogojeva2023_don': 0.45, 'pogojeva2023_sochi': 0.74, 'pogojeva2023_matsesta': 0.73}
HIC = {'NLD', 'DEU', 'FRA', 'ITA'}  # World Bank at sampling time (RUS upper-middle before 2024); B2 sensitivity only
ob = list(csv.DictReader(open(D + 'agent_pack_observations_blinded.csv')))
out = []
for x in ob:
    if x['quantity'] != 'items' or x['variant_role'] != 'primary': continue
    allit = x['material'] in ('all_litter', 'litter')
    rep = REPORTED_P.get(x['obs_id'], REPORTED_P.get(x['source_key']))
    if not allit: p, plo, phi, prule = 1.0, 1.0, 1.0, ''
    elif rep: p, plo, phi, prule = rep, rep, rep, 'P1 reported'
    else: p, plo, phi, prule = P['P'], P['P_5'], P['P_95'], 'P2 pooled'
    m_b2 = 10 ** (b2[0] + b2[2] * (0 if x['country'] in HIC else 1))
    out.append(dict(obs_id=x['obs_id'], source_key=x['source_key'], river=x['river'], country=x['country'], match_status=x['match_status'],
                    m_item_g=round(10 ** mu, 2), m_item_g_lo=round(10 ** (mu - 1.645 * sd), 2), m_item_g_hi=round(10 ** (mu + 1.645 * sd), 1),
                    sigma_B_dex=round(sd, 3), P_plastic=round(p, 3), P_lo=round(plo, 3), P_hi=round(phi, 3),
                    sigma_P_dex=round((math.log10(phi) - math.log10(plo)) / 3.29, 3) if phi > plo else 0.0,
                    conversion_rule='B1v2' + ('+' + prule.split()[0] if prule else ''), m_item_g_B2_sensitivity=round(m_b2, 2)))
with open(D + 'B_applied_v2.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out), 'item rows'); print(out[0]); print([o for o in out if o['P_plastic'] < 1])
# secondary: Stibora rows, swap only the item mass (their effective mass = geometric mean of min and max mass)
cal = list(csv.DictReader(open(D + 'stibora_macroplastic_calibration_data.csv', encoding='utf-8-sig'), delimiter=';'))
sec = []
for c in cal:
    meff = math.sqrt(float(c['max_mass_kg']) * float(c['min_mass_kg'])) * 1000
    sec.append(dict(river=c['river'], stibora_m_eff_g=round(meff, 2), factor_B1=round(10 ** mu / meff, 2), shift_B1_dex=round(mu - math.log10(meff), 3),
                    factor_B2_HIC=round(10 ** b2[0] / meff, 2), shift_B2_HIC_dex=round(b2[0] - math.log10(meff), 3)))
with open(D + 'B_secondary_stibora_swap_v2.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(sec[0])); w.writeheader(); w.writerows(sec)
print(sec[:3])
