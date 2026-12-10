"""Workstream E: apply the pre-registered visibility correction to surface-visual and camera units.

Rule E0_mass_v2 (constant, mass basis), from data/reference/v3/surface_depth_pairs.csv:
  R_mass 1.33, 5-95 % range 1.00-1.60 (pair rivers: Waal 1.57 and IJssel 1.50, Schreyers 2024; Mekong 1.004,
  Haberstroh 2021). v1 = 1.23 (Waal+IJssel merged) is kept for comparison.
Applied only to method_class in {surface_visual, camera}. Never to nets, traps or devices.
No model values are read or used. Writes new columns; the uncorrected columns are kept.

Usage: python scripts/v3_visibility_correction.py IN.csv OUT.csv [E0_mass_v1|E0_mass_v2]
"""
import sys
import pandas as pd

RULES = {"E0_mass_v1": (1.23, 1.00, 1.60), "E0_mass_v2": (1.33, 1.00, 1.60)}
RULE = "E0_mass_v2"  # current; v1 kept for comparison (prereg change C2)
R_MED, R_LO, R_HI = RULES[RULE]
CLASSES = {"surface_visual", "camera"}
COLS = ["plastic_t_yr_ann", "plastic_t_yr_ann_lo", "plastic_t_yr_ann_hi"]


def apply(df: pd.DataFrame, rule: str = RULE) -> pd.DataFrame:
    if rule not in RULES:
        raise ValueError(f"unknown visibility rule {rule!r} (available: {sorted(RULES)})")
    r_med, r_lo, r_hi = RULES[rule]
    df = df.copy()
    m = df["method_class"].isin(CLASSES)
    df["visibility_rule"] = ""
    df.loc[m, "visibility_rule"] = rule
    for c in COLS:
        if c not in df.columns:
            continue
        v = pd.to_numeric(df[c], errors="coerce")
        f = r_lo if c.endswith("_lo") else r_hi if c.endswith("_hi") else r_med
        df[c + "_vis"] = v.where(~m, v * f)
    if "mass_basis" in df.columns:
        df.loc[m, "mass_basis"] = "converted"
    return df


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    rule = sys.argv[3] if len(sys.argv) > 3 else RULE
    out = apply(pd.read_csv(src), rule)
    out.to_csv(dst, index=False)
    print(f"{rule}: corrected {int((out['visibility_rule'] == rule).sum())} rows -> {dst}")
