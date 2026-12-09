"""Build the model-blinded data pack for the observation-recovery subproject (Claude Projects agents).

Writes docs/v3_conversion/agent_pack/:
  observations_blinded.csv  observations_qc.csv without model values, outfall ids or model references in text
  sources.csv               copy of data/reference/v3/sources.csv
Run: .river-env/bin/python scripts/v3_make_agent_pack.py
"""
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/v3_conversion/agent_pack'

# Model outputs, model-outfall identifiers and Meijer-calibration membership.
DROP = ['meijer_ton_yr', 'delta_meijer_ton_yr', 'E_plastic_only', 'v2_ton_yr', 'outfall_idx', 'n_outfalls',
        'outfall_country', 'delta_outfalls_25km', 'match_rule', 'in_meijer_si', 'meijer_overlap']
TEXT = ['notes', 'page_table', 'match_note', 'variant_note', 'extrapolation', 'conversion', 'coord_quality']
MODEL = re.compile(r'meijer\s*(?:et al\.?\s*)?20(?:17|20|21)|meijer\s*(?:si|s\d)|lebreton|v2 model|model_annual'
                   r'|meijer outfall|outfall \d',
                   re.I)
REDACT = '[model reference removed]'


def scrub(text):
    """Remove each clause (split on ; or sentence end) that cites a model or a model outfall."""
    if not text:
        return text
    parts = re.split(r'(;\s*|\.\s+)', text)
    out = [REDACT if MODEL.search(p) else p for p in parts]
    return re.sub(r'(\[model reference removed\][\s;,.]*)+', REDACT + ' ', ''.join(out)).strip()


def main():
    q = pd.read_csv(ROOT / 'data/reference/v3/observations_qc.csv', dtype=str, keep_default_na=False)
    q = q.drop(columns=[c for c in DROP if c in q.columns])
    for c in TEXT:
        q[c] = q[c].map(scrub)
    q = q.rename(columns={'model_test': 'currently_usable'})
    # analysis_unit = campaign|outfall index: replace the outfall index by an opaque unit code
    codes = {u: f'U{i + 1:03d}' for i, u in enumerate(sorted(q.analysis_unit.unique())) if u}
    q['analysis_unit'] = q.analysis_unit.map(lambda u: u.split('|')[0] + '|' + codes[u] if u else u)
    left = [c for c in q.columns if re.search('meijer|lebreton|outfall', c, re.I)]
    assert not q.analysis_unit.str.contains(r'\|\d', regex=True).any()
    hits = sum(q[c].str.contains(r'meijer\s*(?:si|20(?:17|20|21))|lebreton', case=False, regex=True).sum() for c in TEXT)
    assert not left and hits == 0, (left, hits)
    OUT.mkdir(parents=True, exist_ok=True)
    q.to_csv(OUT / 'observations_blinded.csv', index=False)
    pd.read_csv(ROOT / 'data/reference/v3/sources.csv', dtype=str, keep_default_na=False).to_csv(
        OUT / 'sources.csv', index=False)
    print(f'{len(q)} rows, {len(q.columns)} columns -> {OUT}')


if __name__ == '__main__':
    main()
