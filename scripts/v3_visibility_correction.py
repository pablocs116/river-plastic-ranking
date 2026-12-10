"""Workstream E: apply the pre-registered visibility correction to surface-visual and camera units.

Rule E0_mass_v1 (constant, mass basis), from data/reference/v3/surface_depth_pairs.csv:
  R_mass median 1.23, 5-95 % range 1.00-1.60 (two pair rivers: Waal/IJssel, Schreyers 2024; Mekong, Haberstroh 2021).
Applied only to method_class in {surface_visual, camera}. Never to nets, traps or devices.
No model values are read or used. Writes new columns; the uncorrected columns are kept.

Usage: python scripts/v3_visibility_correction.py IN.csv OUT.csv
"""
import sys
import pandas as pd

RULE = "E0_mass_v1"
R_MED, R_LO, R_HI = 1.23, 1.00, 1.60
CLASSES = {"surface_visual", "camera"}
COLS = ["plastic_t_yr_ann", "plastic_t_yr_ann_lo", "plastic_t_yr_ann_hi"]


def apply(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    m = df["method_class"].isin(CLASSES)
    df["visibility_rule"] = ""
    df.loc[m, "visibility_rule"] = RULE
    for c in COLS:
        if c not in df.columns:
            continue
        v = pd.to_numeric(df[c], errors="coerce")
        f = R_LO if c.endswith("_lo") else R_HI if c.endswith("_hi") else R_MED
        df[c + "_vis"] = v.where(~m, v * f)
    if "mass_basis" in df.columns:
        df.loc[m, "mass_basis"] = "converted"
    return df


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    out = apply(pd.read_csv(src))
    out.to_csv(dst, index=False)
    print(f"{RULE}: corrected {int((out['visibility_rule'] == RULE).sum())} rows -> {dst}")
