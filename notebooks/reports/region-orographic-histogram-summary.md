# Regional / orographic (>2 km) precipitation histograms — pooled per-region design (current)

_Updated: 2026-09-01 (from `notebooks/2026-07-21-region-histograms.ipynb` latest run)_

**For:** the agent drafting the reviewer response on regional/orographic extremes (R1 major comment).
**Source notebook:** `notebooks/2026-07-21-region-histograms.ipynb`

**Design change (2026-09-01) — this supersedes the elevation-band version of this report.** The
per-region × elevation-band (1–2/2–3/3–4/4+ km) panels were dropped in favor of **one pooled >2 km
mask per region**, and a fourth region (**West Coast ranges**) was added to cover the Sierra
Nevada / Sierra Madre the reviewer named. Pooling concentrates the samples so the per-region tables
are better supported (the banded Alps cells were empty at 3–4/4+ km), at the cost of the band-resolved
view. Artifacts from the banded design are stale — do not quote from them:
`scratch/region_orographic_stats.nc` and `pngs/region_orographic_histograms.png` (both 2026-08-31,
superseded but kept on disk).

**Current artifacts:**
- `scratch/region_orographic_gt2km_stats.nc` (2026-09-01) — region × model × bin counts,
  histogram-derived percentiles, shared populations. **`pct` coord verified = [99, 99.99, 99.9999].**
- `scratch/region_gt2km_intensity_ratios.csv` (2026-09-01) — the ratio table below.
- `pngs/region_orographic_total_gt2km.png` (2026-09-01) — one histogram panel per region.
- `pngs/region_orographic_boxes_map.png` (2026-09-01) — region boxes over HGTsfc.
- Global >2000 m files (unchanged, 2026-08-30): `scratch/hiro_pp_global_2000m_hist_revisions.nc`,
  `target_global_2000m_stats_revision.nc`, `global_combined_2000m_stats_revisions.nc`.

Config: 2023 full year, 6-hourly `PRATEsfc` (mm/day) on the 3 km refined grid; elevation from
X-SHiELD static `HGTsfc` (mask `> 2000 m`); histogram-derived (CDF-inversion) percentiles over 79
log bins (1–1995 mm/day). **HiRO-PP is the primary configuration** (what the reviewer asked for);
X-SHiELD target is the reference; HiRO-ACE is secondary.

## 1. The global >2000 m confound is fixed — populations match (unchanged)

The earlier global >2000 m comparison was invalid: the target was masked by elevation only (full
global), so its >2000 m population included the Antarctic/Greenland ice-sheet plateaus that the
models (NaN outside their footprint) never sample — a **3.4× population mismatch** (681M target wet
samples vs ~200M model) that dragged the *target* percentiles down and manufactured a spurious model
over-prediction. Fixed by restricting the target to the models' finite-data **footprint** before
masking. Confound check (cell 21, executed in the current record):

| field | >2000 m wet-sample count |
|---|---|
| X-SHiELD target (footprint-matched) | 209,102,404 |
| HiRO-PP | 211,116,332 |
| HiRO-ACE | 198,017,395 |

## 2. Global >2000 m tail — the apparent over-prediction is gone (unchanged)

| percentile | X-SHiELD target | HiRO-ACE | HiRO-PP | HiRO-PP / target | HiRO-ACE / target |
|---|---|---|---|---|---|
| 99th     | 85.8  | 80.4  | 85.3  | 0.99 | 0.94 |
| 99.99th  | 261.3 | 252.3 | 270.2 | 1.03 | 0.97 |
| 99.9999th| 571.3 | 506.8 | 541.0 | 0.95 | 0.89 |

(mm/day, 6-h instantaneous rates.) With ~209M matched wet samples this panel **does** support the
deep tail, so the 99.9999th claim belongs here — not in the per-region tables (§3 gate). Over high
terrain HiRO-PP reaches 0.95 (HiRO-ACE 0.89) of the target 99.9999th — *better* than the global
ocean-inclusive 0.85 / 0.81 (R1 #4 section of the main report). High terrain is **not** a weak spot.

## 3. Per-region pooled >2 km panels (HiRO-PP primary)

Boxes (each masked to `HGTsfc > 2 km`; all inside ±65°, so the §1 confound cannot occur here —
within each region all three fields share the **same 3 km cells** by construction):

| region | lat | lon | >2 km population (cell-times) | target wet samples |
|---|---|---|---|---|
| Andes | (−55, 12) | (280, 296) | 172.0M | 39.0M |
| Alps | (43, 48) | (5, 16) | 5.5M | 2.2M |
| Himalayas | (26, 38) | (71, 101) | 377.4M | 69.6M |
| West Coast ranges | (18, 43) | (233, 256) | 94.1M | 11.3M |

(Andes/Himalayas boxes widened vs the banded design; West Coast ranges spans the Sierra Nevada and
Sierra Madre Occidental, clipping the southern Rockies.)

**Intensity ratio vs target (model percentile / target percentile), from
`region_gt2km_intensity_ratios.csv`:**

| region | model | 99th | 99.99th | 99.9999th |
|---|---|---|---|---|
| Andes | HiRO-PP | 1.00 | **1.05** | (1.08) |
| Andes | HiRO-ACE | 0.95 | 0.97 | (0.92) |
| Alps | HiRO-PP | 1.04 | **1.03** | (1.08) |
| Alps | HiRO-ACE | 0.89 | 0.81 | (1.17) |
| Himalayas | HiRO-PP | 0.99 | **0.99** | (0.90) |
| Himalayas | HiRO-ACE | 0.97 | 0.93 | (0.85) |
| West Coast ranges | HiRO-PP | 0.93 | **0.96** | (1.10) |
| West Coast ranges | HiRO-ACE | 0.82 | 0.91 | (0.88) |

Target absolute percentiles for reference (mm/day, bin-quantized — quote ratios, not these):
Andes 87.3 / 251.2 / 479.6; Alps 95.9 / 242.9 / 319.9; Himalayas 64.8 / 204.7 / 425.4;
West Coast 89.6 / 242.4 / 406.0.

**Sample-count gate (read before quoting any cell).** Expected target wet samples above each
percentile:

| region | above 99.99th | above 99.9999th |
|---|---|---|
| Andes | ~3,900 | **~39** |
| Alps | ~220 | **~2** |
| Himalayas | ~7,000 | **~70** |
| West Coast ranges | ~1,130 | **~11** |

- **The 99.99th column is quotable in all four regions** (Alps is the thinnest at ~220 — fine).
- **The 99.9999th column (parenthesized above) is not strictly quotable per-region** (gate ≥100):
  Andes/Himalayas (~39/~70) are marginal — quote only with an explicit small-sample caveat;
  **Alps (~2) and West Coast (~11) must not be quoted at that level.** The HiRO-ACE Alps "1.17"
  rests on roughly two target samples. The deep-tail claim lives in the global >2000 m panel (§2).
- Verified 2026-09-01: the 99.9999th values are genuinely CDF-interpolated within the tail (each
  sits below its region's last populated bin), not pinned to the sample max — the gate is about
  sampling, not a computation artifact.

**Reading.** HiRO-PP reproduces the per-region >2 km 99.99th intensity **within 5 % in all four
regions** (0.96–1.05) — no systematic over- or under-prediction over high terrain. HiRO-ACE runs
lower throughout (0.81–0.97 at the 99.99th), consistent with coarse-input (ACE2S) error; the Alps
is its weakest region (0.81), which lines up with the ACE2S regional bias pattern (manuscript
Fig. 6) — useful for the reviewer-response sentence attributing HiRO-ACE/HiRO-PP divergence to the
underlying ACE2S biases. The reviewer's named ranges are all covered: Alps (Switzerland),
West Coast ranges (Sierra Nevada, Sierra Madre), Himalayas.

## Caveats the response must respect

1. **Deep tail is per-region unquotable (Alps/West Coast) or marginal (Andes/Himalayas)** — see the
   gate. Quote the per-region **99.99th** and the **global** >2000 m deep tail (§2).
2. **Percentiles are bin-quantized; quote ratios as primary.** `_get_percentiles` inverts the CDF
   with arithmetic bin centers on log bins (biases absolute mm/day high); the bias is identical for
   target and models, so ratios are robust, absolute mm/day approximate. CONUS/Maritime histograms
   elsewhere in the notebook use exact `np.percentile` and are unaffected.
3. **The Himalayas box (71–101 E) includes the Tibetan Plateau interior** — an arid high-plateau
   regime, not terrain-forced enhancement; the pooled ratio is valid (shared cells) but interpret
   the label physically.
4. **Percentile-label bug, fixed 2026-09-01:** an earlier save of `region_orographic_gt2km_stats.nc`
   carried a stale `pct` coord ending in `100.0` while holding 99.9999th *values*; the rebuild
   corrected the coord (verified `[99, 99.99, 99.9999]`, values unchanged and genuinely
   interpolated). If any older copy of the file resurfaces, check the coord first.
5. **Provenance, global >2000 m section (§1–2):** the target >2000 m histogram build cell still has
   `execution_count: null` in the saved notebook (its output `.nc` on disk is from an untracked
   2026-08-30 run; the confound-check cell that consumed it IS in the current record). Re-run that
   cell cleanly before the global numbers go in the manuscript. The per-region §3 build (cells
   26–28) is fully in the current execution record.
6. **Footprint note (global panel only):** `model_footprint` is taken from HiRO-PP's finite data, so
   the §1 target population matches PP to ~1 % but ACE to ~6 %. Lead with HiRO-PP. (Not applicable
   to §3, where populations are shared by construction.)
7. **Pooled histograms carry no spatial information** — they neither confirm nor refute the
   `align_corners`/patch-size registration hypothesis
   (`align-corners-patch-size-orographic-bias.md`); orthogonal question.

## Bottom line

The regional/orographic comment is reportable from the pooled >2 km design: HiRO-PP matches the
target 99.99th intensity within 5 % in all four reviewer-relevant mountain regions (Andes, Alps,
Himalayas, West Coast ranges), HiRO-ACE runs 3–19 % low with the Alps weakest (consistent with
ACE2S Fig. 6 biases), and the deep (99.9999th) tail is carried by the footprint-matched global
>2000 m panel (HiRO-PP 0.95× target), where the sample counts support it. Quote ratios, lead with
HiRO-PP, and do not quote the per-region 99.9999th for Alps or West Coast ranges.
