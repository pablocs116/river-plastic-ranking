"""V3 L2 audit: re-locate every reported number of extractions.csv in its source document.

For each row, the reported value / value_lo / value_hi are searched in the text of the source (PDF or XML),
in several number spellings (1.01, 1,01, 1 700, 1700, 1.7 x 10^3 ...). Each hit is classified as abstract
(first part of the document, before the introduction) or body. Output:
  data/reference/v3/audit_extractions.csv  one row per obs_id: found_value, found_lo, found_hi, where, context
Rows whose value is not found, or found only in the abstract, need a manual check (the Cordova 2021 error was
an abstract subtotal). Computed rows (vanthi2024 raw counts) are skipped.
Run with the venv: .river-env/bin/python -I scripts/v3_audit_extractions.py
"""
import logging
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw/v3'
SRC = {
    'aisyah2022': 'manual/citarum/Aisyah_2022_IOP_Conf._Ser.__Earth_Environ._Sci._950_012011.pdf',
    'cordova2019': 'cordova2019/full.xml',
    'cordova2021': 'manual/round4/cordova2021_jakarta_ppe.pdf',
    'cordova2022': 'manual/citarum/cordova2022_citarum_mpb175_113338.pdf',
    'cordova2023': 'manual/cimandiri/cimandiri2023_emas.pdf',
    'gnann2026': 'gnann2026/10.1038_s44458-025-00007-5.pdf',
    'haberstroh2021': 'manual/openaccess/haberstroh.pdf',
    'hurley2025': 'manual/bago/hurley2025_bago.pdf',
    'kuizenga2023': 'manual/openaccess/kuizenga.pdf',
    'mani2026': 'manual/openaccess/mani2026_threerivers.pdf',
    'mekong2023': 'mekong2023/paper.pdf',
    'odaw2023': 'odaw2023/paper.pdf',
    'procop2024': 'manual/danube_ro/danube_ro2024_enveurope.pdf',
    'rosa2024': 'manual/belem/belem2024_envpollut.pdf',
    'sari2022': 'manual/citarum/1-s2.0-S0025326X22007056-main.pdf',
    'schreyers2024': 'manual/openaccess/schreyers2024_saigon_tides.pdf',
    'stibora2026': 'stibora2026/supp/es6c03752_si_001.pdf',
    'vanemmerik2022_ef': 'earthsfuture2022/paper.pdf',
    'vanemmerik2026': 'manual/round4/saigon_rhine2026_mpb.pdf',
    'vanderwal2015': 'manual/round6/vanderwal2015/vanderwal2015_jrc.pdf',
    'pessenlehner2024': 'manual/round6/10.3389_feart.2024.1426158.pdf',
    'vanemmerik2023': 'manual/round6/10.1038_s44221-023-00092-7.pdf',
    'pinto2024': 'manual/round6/10.1016_j.marpolbul.2023.115813.pdf',
    'pogojeva2023': 'manual/round6/10.3390_jmse11010105.pdf',
    'vancalcar2019': 'manual/round6/vancalcar2019/ERL_14_12_124051_suppdata.xlsx',
    'requiron2022': 'manual/round7/n6/pulauan.pdf',
    'jia2025': 'manual/zenodo/jia2025/jia2025.pdf',
    'pinheiro2025': 'portoviejo/paper/epmc.xml',
    'meijer2020motagua': 'manual/datasets/motagua/motagua.xlsx',
    'mrc2022': 'manual/round7/n8/PlasticReport2022-1.pdf',
}
_cache = {}
# rows checked by hand on 2026-12-08 (value or bound not found automatically, or bounds derived from +/- SD)
MANUAL = {
    'cordova2019_dadap': 'bounds = 2.15 +/- 0.88 t (Results); note: Results swap the item counts of Dadap and Jakarta between two sentences, tonnages consistent (2.15 + 3.56 + 2.61 = 8.32)',
    'cordova2019_jakarta7': 'bounds = 3.56 +/- 0.77 t (Results)',
    'cordova2019_bekasi': 'bounds = 2.61 +/- 1.31 t (Results)',
    'cordova2022_citarum_sea': 'bounds = 1.01 +/- 0.19 t/day (Sec. 3.1)',
    'cordova2023_cimandiri_mouth': 'bounds = 300 +/- 182 kg/day (Abstract, Results)',
    'hurley2025_bago_city': 'Table 2: 4.20 +/- 3.09 items/min x 60',
    'hurley2025_bago_downstream': 'Table 2: 3.34 +/- 3.22 items/min x 60',
    'vanemmerik2026_saigon_nets': 'bounds = 7458 +/- 2255 t/yr (+/- SE, Discussion)',
    'mekong2023_tonlesap_dry': 'Sec. 3: 2.1 x 10^1 - 0.4 x 10^3 kg/day (printed with a different exponent)',
    'eco2024_feza': 'computed: 63 kg plastic (p. 4 bar chart: 32+17+8+5+1 kg) / 31 days; read from user screenshots (issuu viewer, no text layer)',
    'pinheiro2025_portoviejo_2022': 'computed: 2022 plastic OSPAR categories 554.1 kg + 0.09 x filled bags 7,208.8 kg',
    'pinheiro2025_portoviejo_paper': 'computed: paper 6.2 t / 2 yr (Abstract)',
    'meijer2020_motagua_morales': 'computed: May-Oct 2019 monthly fluxes summed (586.26 t) / 184 days',
    'meijer2020_motagua_meijer_si': 'computed: 7 monthly fluxes (625.96 t) x 12/7; equals Meijer 2021 SI S3 (1,072.97 t/yr)',
    'jia2025_binhloi': 'figure: Fig. 11 bar label 3340 items/h (human counting); read by Claude from the embedded image',
    'requiron2022_pulauan': 'computed: 1,636 items over 20 observation hours (Results, Macroplastic Litter Flux)',
    'mrc2022_cantho': 'figure: Fig. 5.3 image (p. 54), "2.16 ton / day" for Can Tho; read by Claude from the embedded image',
    'pessenlehner2024_aschach_gt5mm': 'computed: total plastic 9.4 minus microplastic 4.3 t/yr (both means, Sec. 3.3)',
    'pessenlehner2024_hainburg_gt5mm': 'computed: total plastic 24.7 minus microplastic 10.0 t/yr (both means, Sec. 3.3)',
    'procop2024_moldovaveche': 'bounds by subtraction: total 93-101 minus MiPs 46-51 t/yr (Results)',
}


def text(key):
    if key not in _cache:
        p = RAW / SRC[key]
        if p.suffix == '.xlsx':  # supplementary data: every cell, numbers also rounded as a paper would print them
            import pandas as pd
            cells = []
            for sh in pd.read_excel(p, sheet_name=None, header=None).values():
                for x in sh.to_numpy().ravel():
                    if isinstance(x, float) and x == x:
                        cells += [repr(x), f'{x:.1f}', f'{x:.0f}']
                    elif x == x:
                        cells.append(str(x))
            t = ' ; '.join(cells)
        elif p.suffix == '.xml':
            t = re.sub(r'<[^>]+>', ' ', p.read_text(errors='ignore'))
        else:
            logging.disable(logging.CRITICAL)
            from pypdf import PdfReader
            parts = []
            for pg in PdfReader(str(p)).pages:
                try:
                    parts.append(pg.extract_text() or '')
                except Exception:  # pages with huge vector figures exceed pypdf's parsing budget
                    parts.append('')
            t = ' '.join(parts)
        t = ' '.join(t.split())
        if p.suffix == '.xlsx':  # a data file has no abstract
            _cache[key] = (t, 0)
            return _cache[key]
        m = re.search(r'\b(1\.?\s*Introduction|INTRODUCTION|Introduction)\b', t)
        _cache[key] = (t, m.start() if m and m.start() < len(t) // 2 else min(3000, len(t) // 10))
    return _cache[key]


def spellings(v):
    """number spellings as printed in papers"""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return []
    out = set()
    for d in range(0, 4):
        s = f'{x:.{d}f}'
        if float(s) == x or abs(float(s) - x) < 1e-9 * max(1, abs(x)):
            out |= {s, s.replace('.', ','), s.replace('.', '·')}
            if x >= 1000:
                i, _, f = s.partition('.')
                g = f'{int(i):,}' + ('.' + f if f else '')
                out |= {g, g.replace(',', ' '), g.replace(',', ' ')}
            # trailing-zero spellings as printed in tables (2.3 -> 2.30)
            if '.' in s or d == 0:
                for extra in (1, 2):
                    z = f'{x:.{d + extra}f}'
                    out |= {z, z.replace('.', ',')}
            break
    if x >= 10:  # scientific: 1.7 x 10^3 printed as "1.7 × 10 3" / "1.7×103"
        e = len(str(int(x))) - 1
        m = x / 10 ** e
        for d in (0, 1, 2):
            ms = f'{m:.{d}f}'
            if abs(float(ms) * 10 ** e - x) / x < 1e-6:
                out |= {f'{ms} × 10{e}', f'{ms} × 10 {e}', f'{ms}×10{e}', f'{ms} x 10{e}', f'{ms} · 10{e}', f'{ms}·10{e}'}
    return sorted(out, key=len, reverse=True)


def find(t, intro, v):
    hits = []
    for s in spellings(v):
        for m in re.finditer(r'(?<![\d.,])' + re.escape(s) + r'(?![\d])', t):
            hits.append((m.start(), s))
    if not hits:
        return '', '', ''
    hits.sort()
    where = 'body' if any(h[0] >= intro for h in hits) else 'abstract_only'
    first_body = next((h for h in hits if h[0] >= intro), hits[0])
    ctx = t[max(0, first_body[0] - 90): first_body[0] + 60]
    return where, len(hits), ctx


def main():
    e = pd.read_csv(ROOT / 'data/reference/v3/extractions.csv', dtype=str, keep_default_na=False)
    rows = []
    for r in e.itertuples():
        if r.source_key not in SRC:
            rows.append(dict(obs_id=r.obs_id, source_key=r.source_key, status='computed_or_no_text'))
            continue
        t, intro = text(r.source_key)
        rec = dict(obs_id=r.obs_id, source_key=r.source_key, unit=r.unit, value=r.value, value_lo=r.value_lo, value_hi=r.value_hi)
        for f in ('value', 'value_lo', 'value_hi'):
            w, n, ctx = find(t, intro, getattr(r, f)) if getattr(r, f) else ('n/a', '', '')
            rec[f'{f}_where'], rec[f'{f}_n'] = w, n
            if f == 'value':
                rec['context'] = ctx
        # unit-converted values: look for the number as printed in the paper's unit
        if rec['value_where'] in ('', 'abstract_only') and r.value:
            for f, why in ((1e-3, 'x1000 (t->kg)'), (1e3, '/1000'), (1 / 60, 'x60 (per min->per h)'), (1 / 24, 'x24')):
                w, n, ctx = find(t, intro, round(float(r.value) * f, 6))
                if w == 'body':
                    rec['value_where'], rec['context'], rec['note'] = 'body_converted', ctx, why
                    break
        lo_ok = rec['value_lo_where'] in ('body', 'n/a')
        hi_ok = rec['value_hi_where'] in ('body', 'n/a')
        if rec['value_where'] in ('body', 'body_converted'):
            rec['status'] = 'ok' if (lo_ok and hi_ok) else 'ok_value_CHECK_bounds'
        elif rec['value_where'] == 'n/a' and lo_ok and hi_ok:
            rec['status'] = 'ok_range'
        elif rec['value_where'] == '' and r.value_lo and lo_ok and hi_ok:
            rec['status'] = 'ok_bounds_value_derived'
        else:
            rec['status'] = 'CHECK_abstract_only' if rec['value_where'] == 'abstract_only' else 'CHECK_not_found'
        rows.append(rec)
    a = pd.DataFrame(rows)
    for oid, why in MANUAL.items():
        k = a.obs_id == oid
        a.loc[k, 'status'] = 'ok_manual'
        a.loc[k, 'manual_note'] = why
    a.to_csv(ROOT / 'data/reference/v3/audit_extractions.csv', index=False)
    print(a.status.value_counts().to_string())
    with pd.option_context('display.width', 250, 'display.max_colwidth', 120, 'display.max_rows', 200):
        print(a[~a.status.isin(['ok', 'ok_range', 'ok_bounds_value_derived'])][['obs_id', 'unit', 'value', 'value_lo', 'value_hi', 'value_where', 'value_lo_where', 'value_hi_where', 'status', 'note' if 'note' in a else 'status']].to_string(index=False))


if __name__ == '__main__':
    main()
