# Handoff for Claude Code: close Workstream A and tidy the working tree

State on 2026-12-10 15:30 (Madrid): `main` has two Workstream A commits, `3164c1f` and `225b8fb`, with
coordinates for 36 sites and the match overrides. The pipeline has been rerun after `225b8fb`. What remains is to
commit the analysis outputs and to separate the changes made by the other threads.

## 1. Inspect (change nothing yet)
```bash
git status --short
git diff --stat
git diff scripts/v3_rank_tests.py scripts/v3_revalidate.py scripts/v3_other_models.py
```

## 2. Commit A's analysis outputs
These files are the reruns made after `225b8fb`: `data/reference/v3/accuracy_metrics.csv`,
`data/reference/v3/ranktest_*.csv`, `results/map/v3_map_*.csv`.
- If `git diff` on `scripts/v3_rank_tests.py` shows that its change affects `ranktest_*.csv`, commit that script
  together with those outputs, with a message that says so. Do not commit outputs whose generating code is
  uncommitted.
- Otherwise:
```bash
git add data/reference/v3/accuracy_metrics.csv data/reference/v3/ranktest_*.csv results/map/v3_map_*.csv
git commit -m "V3: rerun accuracy, rank tests and map export after Workstream A"
```

## 3. Rerun and commit Workstream E's comparison
`scripts/v3_visibility_compare.py` (thread E) was run before Workstream A, so rerun it on the current base:
```bash
.river-env/bin/python scripts/v3_visibility_compare.py
git add scripts/v3_visibility_compare.py results/v3_visibility_E0_mass_v1_comparison* docs/v3_conversion/E_preregistration.md
git commit -m "V3 E: visibility comparison rerun on the post-Workstream-A database"
```

## 4. Changes that belong to other threads (ask Pablo before committing)
- `scripts/v3_revalidate.py`, `scripts/v3_other_models.py`: probably from the map/revalidation thread (rerun with all
  units). Show Pablo the diff and commit them separately if he confirms.
- `docs/v3_email_brief_for_claude.md`, `results/calibrated_*.png`: unknown thread. Ask.
- `results/v3_before_workstreamA/`: local "before" copy. Do not commit; add it to `.gitignore` or leave it.
- `.claude/`: do not commit.

## Rules
- Do not edit `extractions.csv` or `site_match_overrides.csv`: they are already committed.
- Do not push unless Pablo asks.
- One remaining Workstream A item, for Pablo: BKB-Grogol (`vancalcar2019_ciliwung_bkb_grogol`) has no
  coordinates, because the two locators disagree by 2.5 km.
