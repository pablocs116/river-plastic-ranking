"""Assemble the V3 database release package (for Zenodo) from data/reference/v3.

Output: data/zenodo_v3/river-plastic-flux-observations-v<version>/   (gitignored)
        data/zenodo_v3/river-plastic-flux-observations-v<version>.zip
        data/zenodo_v3/zenodo_metadata.json   (fields for the Zenodo upload form / API)
The package holds the database CSVs, README, sources, licence, citation file and the pipeline scripts.
Analysis outputs (revalidation_*, redteam_*) are not part of the database release.
Run with the venv: .river-env/bin/python -I scripts/v3_release.py --version 3.1.0

From v3.1.0 the package also holds conversion/ (the pre-registered item-count, annualisation and visibility
conversions) and CHANGELOG.md. A new version gets its own DOI from Zenodo: upload it with "New version" on the
v3.0.0 record, so the metadata names v3.0.0 as the previous version instead of reusing its DOI.
"""
import argparse
import hashlib
import json
import shutil
import zipfile
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
OUT = ROOT / 'data/zenodo_v3'
DATA = ['observations_qc.csv', 'extractions.csv', 'observations.csv', 'site_matches.csv', 'multi_sites.csv',
        'site_match_overrides.csv', 'sources.csv', 'lit_candidates.csv', 'audit_extractions.csv', 'manual_findings.csv']
CODE = ['v3_build_observations.py', 'v3_match_sites.py', 'v3_qc.py', 'v3_visibility_correction.py', 'v3_audit_extractions.py', 'v3_release.py',
        'v3_C_apply.py', 'v3_item_rows_table.py']
# conversions of item counts and snapshots (Workstreams B, C, E; pre-registrations in docs/v3_conversion/), from v3.1.0
CONV = ['item_rows_harmonised.csv', 'annualised_C.csv', 'annualisation_rule.csv', 'item_mass_reference_v2.csv',
        'item_mass_applied_B_v2.csv', 'surface_depth_pairs.csv']
PREREG = ['B_preregistration.md', 'B_final_rule.md', 'C_preregistration.md', 'C_final_report.md', 'E_preregistration.md',
          'E_final_report.md']
DOI_V300 = '10.5281/zenodo.24983625'  # DOI of v3.0.0; later versions get their own DOI from Zenodo
DOI_V310 = '10.5281/zenodo.25418308'  # v3.1.0, published 2026-12-19 (concept DOI of all versions: 10.5281/zenodo.24983624)
TITLE = 'Harmonised river macroplastic flux observations (V3 database)'
AUTHOR = dict(family='Cabriada Sierra', given='Pablo', affiliation='Instituto de Nanociencia y Materiales de Aragón (INMA), CSIC – Universidad de Zaragoza',
              orcid='0009-0001-0699-4013')
LICENCE = """Creative Commons Attribution 4.0 International (CC BY 4.0)
https://creativecommons.org/licenses/by/4.0/

You may share and adapt this database for any purpose, provided you give appropriate credit (cite this
dataset and the original studies listed in sources.csv), link to the licence and indicate changes.
Values are factual data from the cited sources; third-party datasets keep their own terms (see README.md).
The scripts in code/ are MIT-licensed (see the project repository).
"""


def checks():
    q = pd.read_csv(REF / 'observations_qc.csv')
    s = pd.read_csv(REF / 'sources.csv')
    a = pd.read_csv(REF / 'audit_extractions.csv')
    assert q.obs_id.is_unique, 'duplicate obs_id'
    assert set(q.source_key) <= set(s.source_key), set(q.source_key) - set(s.source_key)
    bad = a[~a.status.isin(['ok', 'ok_range', 'ok_bounds_value_derived', 'ok_manual', 'computed_or_no_text'])]
    assert bad.empty, f'unresolved audit rows: {bad.obs_id.tolist()}'
    y = q[q.model_test == 'y']
    return dict(n_obs=len(q), n_sources=q.source_key.nunique(), n_rivers=q.river.nunique(), n_countries=q.country.nunique(),
                n_model_test=len(y), n_units=y.analysis_unit.nunique(), n_rivers_test=y.river.nunique(),
                n_countries_test=y.country.nunique())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--version', default='3.0.0')
    v = ap.parse_args().version
    st = checks()
    name = f'river-plastic-flux-observations-v{v}'
    pkg = OUT / name
    if pkg.exists():
        shutil.rmtree(pkg)
    (pkg / 'code').mkdir(parents=True)
    for f in DATA:
        shutil.copy2(REF / f, pkg / f)
    shutil.copy2(REF / 'README.md', pkg / 'README.md')
    for f in CODE:
        shutil.copy2(ROOT / 'scripts' / f, pkg / 'code' / f)
    if v != '3.0.0':
        (pkg / 'conversion' / 'preregistrations').mkdir(parents=True)
        for f in CONV:
            shutil.copy2(REF / f, pkg / 'conversion' / f)
        for f in PREREG:
            shutil.copy2(ROOT / 'docs/v3_conversion' / f, pkg / 'conversion' / 'preregistrations' / f)
        shutil.copy2(REF / 'CHANGELOG.md', pkg / 'CHANGELOG.md')
    (pkg / 'LICENSE.txt').write_text(LICENCE)
    (pkg / 'CITATION.cff').write_text(f"""cff-version: 1.2.0
message: "If you use this database, please cite it and the original studies listed in sources.csv."
title: "{TITLE}"
type: dataset
version: "{v}"
date-released: "{date.today().isoformat()}"
license: CC-BY-4.0
doi: "{DOI_V300 if v == '3.0.0' else '(assigned by Zenodo on publication)'}"
authors:
  - family-names: "{AUTHOR['family']}"
    given-names: "{AUTHOR['given']}"
    affiliation: "{AUTHOR['affiliation']}"
    orcid: "https://orcid.org/{AUTHOR['orcid']}"
repository-code: "https://github.com/pablocs116/river-plastic-ranking"
""")
    # checksums
    lines = []
    for p in sorted(pkg.rglob('*')):
        if p.is_file():
            lines.append(f'{hashlib.md5(p.read_bytes()).hexdigest()}  {p.relative_to(pkg).as_posix()}')
    (pkg / 'MD5SUMS.txt').write_text('\n'.join(lines) + '\n')
    z = OUT / f'{name}.zip'
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(pkg.rglob('*')):
            if p.is_file():
                zf.write(p, f'{name}/{p.relative_to(pkg).as_posix()}')
    desc = (f"<p>A database of measured river plastic fluxes compiled from the literature and open datasets, harmonised to "
            f"plastic tonnes per year, matched to HydroRIVERS and to the Meijer et al. (2021) river outfalls, and quality-"
            f"controlled for model validation: {st['n_obs']} observations from {st['n_sources']} sources "
            f"({st['n_rivers']} rivers, {st['n_countries']} countries); {st['n_model_test']} observations in "
            f"{st['n_units']} independent units ({st['n_rivers_test']} rivers, {st['n_countries_test']} countries) "
            f"flagged for model comparison. Each value is traceable to a page or table of its source and was re-located "
            f"in the source text. See README.md for columns, methods and limitations.</p>")
    if v != '3.0.0':
        desc += ("<p>Version " + v + " adds observations and the pre-registered conversions of item counts and "
                 "snapshots to annual plastic mass (folder conversion/); see CHANGELOG.md.</p>")
    rel = [dict(identifier='https://github.com/pablocs116/river-plastic-ranking', relation='isSupplementTo', scheme='url'),
           dict(identifier='10.5281/zenodo.20793131', relation='references', scheme='doi'),
           dict(identifier='10.1126/sciadv.aaz5803', relation='references', scheme='doi')]
    if v != '3.0.0':
        rel.append(dict(identifier=DOI_V300, relation='isNewVersionOf', scheme='doi'))
    md = dict(title=TITLE, upload_type='dataset', version=v, description=desc, access_right='open', license='cc-by-4.0')
    if v == '3.0.0':
        md['doi'] = DOI_V300
    meta = dict(metadata=dict(**md,
        creators=[dict(name=f"{AUTHOR['family']}, {AUTHOR['given']}", affiliation=AUTHOR['affiliation'], orcid=AUTHOR['orcid'])],
        keywords=['river plastic', 'macroplastic', 'plastic flux', 'marine litter', 'model validation', 'Meijer 2021', 'HydroRIVERS'],
        related_identifiers=rel))
    (OUT / f'zenodo_metadata_v{v}.json').write_text(json.dumps(meta, indent=2, ensure_ascii=False))
    print(f'{z} ({z.stat().st_size / 1e6:.2f} MB)', st)


if __name__ == '__main__':
    main()
