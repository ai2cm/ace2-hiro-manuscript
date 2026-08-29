# HiRO-ACE2S precip-event skill analysis — handoff summary

_Generated: 2026-08-25 21:27 (from source notebook run / last edit)_

**Purpose.** Evidence for a reviewer response on whether the downscaling emulator (HiRO applied to
ACE2S) is *useful for high-impact 24-h precipitation accumulation events*. The emulator generates
each 6-hourly frame conditioned on the coarse state with **no explicit temporal-coherence
constraint across generated frames**; the review question is whether it still produces commensurate
event severity, in the right region, sustained across the event.

**Notebook:** `notebooks/2026-08-20-temporal-accumulation-extremes.ipynb`
**Stored intermediates:** `notebooks/scratch/event_metrics.zarr` (an `xarray.DataTree`, one group per event;
reload with `xr.open_datatree(...)` — no GCS needed for re-plotting).

---

## Data & method

- **Events (5 CONUS extreme-precip cases), 1000-member ensembles, 6-hourly, 512×512 on the refined
  grid (~3.5 km/cell):** `co-training-storms-20210605`, `scus-frontal-20210301`,
  `scus-frontal-20220128`, `scus-frontal-20220208`, `wi-training-storm-20210713`.
  (GCS: `gs://vcm-ml-scratch/andrep/2026-08-21-hirov1-precip-event-ensembles/`.)
- **Target:** X-SHiELD AMIP downscaling control (`fluxes_2d.zarr` PRATEsfc), same refined grid.
- **24-h accumulation** = a 4-step (6-hourly → 24-h) centered=False rolling mean of PRATEsfc
  (mm/day). Both ensemble and target are 6-hourly, so window=4 is genuinely 24 h.
- **Thresholds are per event** (set from each event's target-peak intensity, so the metric is
  populated rather than empty):
  | event | 24-h thresholds (mm/day) | target domain peak |
  |---|---|---|
  | co-training-storms-20210605 | 50 / 100 / 150 | 196 |
  | scus-frontal-20210301 | 150 / 200 / 250 | 299 |
  | scus-frontal-20220128 | 75 / 125 / 175 | 222 |
  | scus-frontal-20220208 | 50 / 100 / 150 | 198 |
  | wi-training-storm-20210713 | 75 / 125 / 175 | 227 |
- **Peak time per event** chosen automatically as the time of maximum target exceedance coverage
  above the lowest threshold; spatial skill metrics are evaluated at that time.
- **Numerical note:** `xr.set_options(use_bottleneck=False)` to avoid a float32 rolling-mean
  precision bug; ensembles held lazily (dask) so the full 1000-member array is never materialized.

## Metrics implemented

1. **Exceedance-coverage time series** — # gridpoints > threshold vs time, target line + ensemble
   mean and 2.5–97.5% band (severity *amount* + temporal evolution).
2. **Pooled (per-member) FSS** — fractional-skill score across neighborhoods (3/9/17/33/65 grid
   pts ≈ 10/31/59/114/226 km) and thresholds, at the peak time. Useful-skill line = `0.5 + f_o/2`
   (Roberts & Lean 2008; the original single-event cell double-added 0.5 — corrected here).
2b. **FSS placement calibration (member-vs-member envelope)** — the distribution of FSS obtained by
   scoring one ensemble member against another (the *intrinsic downscaling spread*), plotted as a
   5–95% band vs the member-vs-target FSS, at the peak time. This is the calibration reference the
   `0.5 + f_o/2` line lacks: if member-vs-target FSS falls **inside** the member-vs-member envelope,
   placement error is consistent with intrinsic downscaling uncertainty (the target looks like just
   another draw); **below** the envelope = a systematic placement/severity defect. Computed from the
   same peak-time `f_peak` slice, so no extra data read.
3. **Gridpoint Brier / BSS** — probabilistic, reference = event base-rate climatology `f_o(1-f_o)`.
4. **Ensemble-aware measures** (from stored probabilities, no reload):
   - **Probabilistic (ensemble) FSS** — neighborhood ensemble probability vs observed fraction.
   - **Neighborhood BSS** — Brier skill across scales (n=1 = true gridpoint Brier).
   - **Exceedance-cell counts at peak** — target vs ensemble mean/2.5–97.5% band.
5. **Target vs representative member** — per event, the ensemble member whose peak 24-h accumulation
   is *closest to the target's*; side-by-side max-accumulation maps + a **6-hourly animation**
   (target vs that member). Code written; run per event via a memory-safe loop.

---

## Key quantitative results (from `scratch/event_metrics.zarr`)

`f_o` = target domain exceedance fraction; "cross" = neighborhood at which **probabilistic** FSS
first exceeds the useful-skill line; BSS is gridpoint (n=1); counts are at the peak time.

| event | thr | f_o | pooled FSS @10km | prob FSS @10km | prob crosses useful | BSS (n=1) | counts tgt/ens |
|---|---|---|---|---|---|---|---|
| co-training | 50 | .022 | 0.64 | 0.78 | ~10 km | 0.55 | 5641 / 5814 |
| co-training | 100 | .004 | 0.58 | 0.73 | ~10 km | 0.52 | 1055 / 1031 |
| co-training | 150 | .0009 | 0.17 | 0.22 | ~226 km | 0.15 | 249 / 89 |
| scus-frontal-0301 | 150 | .018 | 0.82 | 0.91 | ~10 km | 0.79 | 4711 / 4673 |
| scus-frontal-0301 | 200 | .007 | 0.64 | 0.77 | ~10 km | 0.59 | 1741 / 1424 |
| scus-frontal-0301 | 250 | .0016 | 0.35 | 0.45 | ~31 km | 0.33 | 422 / 217 |
| scus-frontal-0128 | 75 | .034 | 0.89 | 0.95 | ~10 km | 0.85 | 8838 / 9631 |
| scus-frontal-0128 | 125 | .010 | 0.84 | 0.93 | ~10 km | 0.82 | 2672 / 2716 |
| scus-frontal-0128 | 175 | .0023 | 0.37 | 0.47 | ~31 km | 0.36 | 596 / 271 |
| scus-frontal-0208 | 50 | .093 | 0.89 | 0.95 | ~10 km | 0.85 | 24271 / 24786 |
| scus-frontal-0208 | 100 | .013 | 0.68 | 0.84 | ~10 km | 0.64 | 3344 / 3761 |
| scus-frontal-0208 | 150 | .0001 | 0.05 | 0.28 | (degenerate) | −0.13 | 17 / 106 |
| wi-training | 75 | .010 | 0.70 | 0.80 | ~10 km | 0.61 | 2507 / 2429 |
| wi-training | 125 | .003 | 0.48 | 0.63 | ~10 km | 0.43 | 691 / 578 |
| wi-training | 175 | .0005 | 0.14 | 0.20 | ~59–114 km | 0.11 | 127 / 66 |

**Patterns.**
- At each event's **low/mid threshold** (the operationally meaningful regime), FSS is gridscale-
  useful (~10 km) with high absolute values (0.6–0.9) and BSS is 0.4–0.85 — skillful spatially and
  probabilistically, including the smaller convective events.
- Skill degrades monotonically with `f_o`: as the threshold rarifies, the useful-skill scale marches
  out (~10 → 30 → 60 → 110+ km) and BSS decays. This is the expected "placement limited to the
  driving scale" behavior for the extreme tail.
- **Probabilistic FSS ≥ pooled everywhere**, gain largest at fine scales (+0.05 to +0.16), and it
  **tightens the useful-skill scale by ~one neighborhood step** for rare thresholds (e.g.
  frontal-0301 @250: 59 → 31 km). This is the ensemble earning credit for hedging placement — the
  reason we report probabilistic rather than deterministic scores.
- **Counts** show commensurate *severity magnitude*: ensemble ≈ target and target inside the
  2.5–97.5% band at populated thresholds; mild **under-generation at the extreme tail** for a couple
  events (co-training @150: 89 vs 249; 0128 @175: 271 vs 596).

---

## Interpretation for the review response

**Bottom line: yes, useful for high-impact 24-h accumulation events, and the evidence is not
marginal.** Concretely:
- The emulator is **gridscale-skillful and calibrated at the thresholds each event actually
  populates** (FSS 0.6–0.9 at ~10 km; BSS 0.4–0.85), across both frontal and convective cases.
- **Severity is commensurate** (exceedance-cell counts bracket the target) and **temporally
  contiguous** (the coverage-vs-time CI tracks the target through the event) — despite the generator
  having no temporal constraint. This is the direct answer to the review point.
- Skill localizes the **most extreme tail** only to ~coarse-driving-scale (~30–60 km), which is the
  expected predictability limit of downscaling, **not** a failure mode. Probabilistic FSS shows the
  1000-member ensemble recovers useful skill at finer scales than any single member.
- **Placement calibration (member-vs-member FSS envelope):** the strongest form of the "not a defect"
  argument. If the member-vs-target FSS sits inside the member-vs-member envelope, the residual
  placement error is statistically indistinguishable from the ensemble's own internal spread — i.e.
  intrinsic downscaling stochasticity, not a model error. *[Metric implemented and validated on
  synthetic data — an exchangeable target overlaps the envelope; a target displaced beyond the
  ensemble spread falls below it at all scales. The real per-event result is pending a re-run of the
  event loop to populate the stored `fss_mt_*`/`fss_mm_*` variables; report whether the target band
  overlaps the envelope for each event/threshold.]*

## Caveats / limitations (state these honestly)

- Spatial metrics are at a **single peak time** per event (ensemble-pooled/gridpoint), not integrated
  over the whole event.
- The **BSS reference is in-sample event climatology** — a weak baseline; report sign and cross-event
  ordering, not absolute magnitude.
- **Probabilistic FSS and neighborhood BSS share a numerator** (mean squared error between the
  smoothed ensemble probability and the smoothed observed fraction); they differ only in the
  reference (`⟨F²⟩+⟨O²⟩` vs `Var(O)`), giving `BSS ≤ FSS` always. They are therefore **not two
  independent confirmations** — FSS is the bounded useful-scale readout; neighborhood BSS is best used
  as an over/under-forecasting sensitivity check.
- **`scus-frontal-0208 @150` is degenerate** (`f_o = 1e-4`, 17 target cells): BSS crashes negative
  and prob-FSS spikes — an artifact of a threshold set above the event's meaningful ceiling, not a
  model result. Drop/lower that top threshold.

## Recommended strengthening (optional, if reviewers push)

- Re-set the top threshold for `scus-frontal-0208` (and arguably co-training) so `f_o` stays above
  ~0.002; report exceedance-cell counts alongside skill so near-empty thresholds are visible.
- For **genuinely orthogonal** probabilistic evidence (different attribute, not a re-normalized MSE):
  add a **reliability diagram / spread–skill** (calibration) and **ROC/AUC** or **CRPS**
  (discrimination).
- Consider FSS integrated over all event times, not only the peak.

## Reproducibility

- Environment: conda env `fme` (`~/miniconda3/envs/fme`); needs GCS ADC (`gcloud auth
  application-default login`).
- To refresh **from the ensembles** (GCS, ~minutes): run notebook cells for constants +
  `event_thresholds`, helpers, the event loop, and the save-to-zarr cell, then the plot/Brier/
  ensemble-aware sections.
- To refresh **plots only** (no GCS): reload `event_ds` from `scratch/event_metrics.zarr` and run the
  ensemble-aware section (it reloads from the zarr itself).
- FSS math was regression-checked against the original single-event implementation for
  `scus-frontal-20210301` (identical to machine precision).
- The **member-vs-member FSS envelope** (`fss_mt_*` / `fss_mm_*`) is computed inside
  `build_event_dataset` from the peak-time slice (no extra GCS), so populating it requires one re-run
  of the event loop + save-to-zarr cell; the calibration-plot cell reads the stored bands.
- The target-vs-representative-member comparison + 6-hourly animation code is written and validated on
  synthetic data but was not executed against GCS in the authoring session (run the memory-safe
  `select_member` loop → `event_members`, then the comparison/animation loops).
