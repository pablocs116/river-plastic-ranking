# Hand-off to Claude Code: Workstream E (visibility correction)

Run docs/v3_conversion/handoff_workstreamA_claude_code.md first: its point 2 already reruns and commits
scripts/v3_visibility_compare.py and its results. This file only covers what remains for E.

Context: docs/v3_conversion/E_preregistration.md (frozen, 105b550), E_interim_report.md, E_final_report.md,
data/reference/v3/surface_depth_pairs.csv (3bcdb80). Rule E0_mass_v1 (×1.23, 5–95 % 1.0–1.6) is in
scripts/v3_visibility_correction.py. Do not change its numbers; any change goes in the prereg change log (§8), and both
versions are reported.

1. **Ownership of the uncommitted edits.** In `scripts/v3_revalidate.py`, `scripts/v3_other_models.py` and
   `scripts/v3_rank_tests.py`, the `rule=None` / `visibility()` / `V3_VISIBILITY` changes belong to E. Commit those hunks
   (`git add -p`) in an E commit. Any other hunk in those files belongs to the map thread: ask Pablo before committing it.
   Check that with `V3_VISIBILITY` unset the outputs are identical to the committed ones.
2. **Make the env var safe.** When `V3_VISIBILITY` is set, the scripts must write suffixed files (`*_vis.csv`) and never
   overwrite the uncorrected outputs in data/reference/v3.
3. **Pipeline hook.** Run v3_visibility_correction.py after v3_qc.py, so that the `*_vis` columns and `visibility_rule`
   exist in the observation table. The default analysis stays uncorrected.
4. **Final numbers.** Once the rerun from A's handoff is done, copy the new comparison table into
   docs/v3_conversion/E_final_report.md (it currently shows the 66-unit run made before A's commit).
5. **Paper.** In docs/v3_paper_outline.md, add one methods paragraph and one results table. The visual-count offset is
   about −1.2 dex. The submerged load explains about 0.1 dex of it in mass (R_mass 1.0–1.5), even though most items are
   submerged (R_items 3–25).
6. **New pair data** (when Pablo gets it). Add rows to surface_depth_pairs.csv following addenda A1/A2: a top-layer pair
   is a lower bound, and the integration follows scripts/v3_E_oswald2025_Rnet.py. Then refit E0. Once there are ≥ 4 pair
   rivers in mass, evaluate E1 (log u*) and E2a with leave-one-river-out, under the frozen selection rule.

7. **Rule update E0_mass_v2** (prereg change C2): scripts/v3_visibility_correction.py now defaults to v2 (×1.33) and
   keeps v1 (×1.23). Accept `V3_VISIBILITY=E0_mass_v2` as well as v1, and in v3_visibility_compare.py report
   uncorrected, v1 and v2 side by side.

No push.
