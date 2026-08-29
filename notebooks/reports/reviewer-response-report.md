# Reviewer response evidence report — HiRO manuscript (R1 major comments)

_Generated: 2026-08-29 00:51 (from source notebook run / last edit)_

**Compiled:** 2026-08-29. Organized by reviewer comment. Each section gives: the ask, the
evidence source (notebook + stored intermediates), the headline numbers, caveats, and suggested
wording. Configuration is labeled per section — **HiRO-ACE** = HiRO driven by ACE2S coarse output;
**HiRO-PP** = perfect-prognosis, HiRO given true coarsened X-SHiELD input (an *upper bound* on
skill, no coarse-model input error).

---

## R1 #1 — HiRO-vs-ACE2S bias decomposition by spatial scale

**Ask.** Coarsen the total HiRO-ACE 2023 precip bias to ~100 km and compare to the ACE2S bias;
coarsen the HiRO-PP bias the same way; add a bicubic-of-ACE2S baseline.

**Source.** `notebooks/2026-07-20-hiro-ace2s-bias-decomposition.ipynb`. Config: **HiRO-ACE**
(member ic0000) and **HiRO-PP**, 2023 annual-mean `PRATEsfc` (mm/day), 65S–65N. Coarsening `L` =
32× cos-lat block mean (mean-preserving projection onto ACE2S's ~1°/100 km grid). Metrics
unweighted over 65S–65N (manuscript convention); reductions in float64. `L` validated against
ACE2S's official 1° scoring target (MAE 0.026 mm/day).

**Headline numbers — RMS bias (mm/day):**

| field | 3 km | 100 km |
|---|---|---|
| HiRO-ACE (combined) | 0.900 | 0.806 |
| HiRO-PP (perfect) | 0.349 | **0.027** |
| bicubic(ACE2S) baseline | 0.959 | 0.808 |
| ACE2S coarse bias | — | 0.799 |

Consistency/conservation check `L(HiRO-ACE) − ACE2S` = RMS **0.038 mm/day** (near zero:
downscaling conserves the coarse mean). HiRO conserves far better than bicubic: 0.04 vs 0.20.

**Noise context (RMS @100 km, 65S–65N):** single-member ACE2S bias 0.799 → 10-member ensemble-mean
0.619 (systematic-error upper bound); ACE2S internal-variability std 0.501 (noise floor); X-SHiELD
11-yr interannual std 0.624. Forcing-sync verified: ACE2S(2023) best-matches X-SHiELD 2023 (RMS
0.62 vs 0.70–1.08 for other years). corr(|ACE2S bias|, interannual std) = 0.57.

**Conclusions.**
- The large-scale (≥100 km) HiRO-ACE bias is **inherited from ACE2S, not added by downscaling**:
  HiRO-ACE 100 km bias (0.806) ≈ ACE2S bias (0.799), and the downscaling-added large-scale bias
  is only 0.038 RMS.
- HiRO-PP's ~zero 100 km bias (0.027) shows its residual error (0.349 at 3 km) is **almost
  entirely sub-100 km** — introduced by the downscaling step and removed by coarsening.
- **Bicubic baseline:** at 100 km it just recovers ACE2S (0.808 ≈ 0.799), so it is only
  informative at 3 km, where HiRO-ACE (0.90) modestly beats bicubic (0.96) and conserves the
  coarse mean far better (0.04 vs 0.20).

**Caveats.** Signed global-mean bias is tiny (regional biases cancel) — report magnitude (RMS/MAE),
not signed mean. Do **not** quadrature-subtract noise from bias (not robust for a single
realization; report measured quantities only). 2024 excluded from interannual stats (corrupted
annual-mean artifact).

**Suggested wording.** The HiRO-ACE time-mean precipitation bias is dominated by large scales that
are inherited from the ACE2S driver: coarsened to ACE2S's native ~100 km grid, the HiRO-ACE bias
(0.81 mm/day RMS) matches the ACE2S bias itself (0.80) to within 0.01 mm/day, and the
bias added by the downscaling step at ≥100 km is negligible (0.04 RMS). Given true coarse input
(HiRO-PP), the ~100 km bias essentially vanishes (0.03), confirming that HiRO's own error is a
fine-scale (<100 km) contribution. A naive bicubic upsampling of ACE2S is indistinguishable from
ACE2S at 100 km and worse than HiRO at 3 km, and conserves the coarse mean far less faithfully.

---

## R1 major — Spread–skill ratio for HiRO-PP (reliability curves)

**Ask.** Spread–skill ratio for HiRO-PP; reliability curves on PRATEsfc thresholds.

**Source.** `notebooks/2026-07-21-spread-skill-plots.ipynb`. Config: **HiRO-PP**, 2023 full year,
`PRATEsfc` (mm/day) vs X-SHiELD target on the refined grid. CONUS (`conus_val_2023`, 12 members)
and Maritime Continent (`MaritimeContinent_2023`, 4 members). Stored:
`results_downloads/conus_ssr_1d_results.nc`, `maritime_ssr_1d_results.nc`.

**Metric.** Per (gridpoint, time): ensemble mean, unbiased across-member spread (std, ddof=1), and
squared error of the mean. Samples binned by ensemble spread (log bins); SSR = spread / RMSE.
Calibration target is the finite-ensemble ideal √((M+1)/M) = 1.04 (CONUS, M=12), 1.12 (Maritime,
M=4). Samples masked to ensemble mean > 0.1 mm/day.

**Headline numbers — SSR by spread bin:**

| spread bin (mm/day) | CONUS SSR (ideal 1.04) | Maritime SSR (ideal 1.12) |
|---|---|---|
| total (pooled) | 1.0 | 0.9 |
| 0.1–1 | 0.3 | 0.1 |
| 1–10 | 0.7 | 0.3 |
| 10–100 | 1.0 | 0.9 |
| 100–∞ | 1.4 | 1.4 |

**Conclusions.**
- **Aggregate calibration is good** (CONUS total 1.0 vs ideal 1.04; Maritime 0.9 vs 1.12).
- The ensemble is **under-dispersive at light precip** (SSR ≪ 1 in the 0.1–1 and 1–10 mm/day
  bins) — spread underestimates error where the signal is weak.
- **Well calibrated at heavy rain (10–100 mm/day):** SSR ≈ 1.0 (CONUS), 0.9 (Maritime) — the
  operationally important intensity range.
- Mildly **over-dispersive at the most extreme events** (100+ mm/day, SSR 1.4), on small samples.
- Maritime (4 members) is more under-dispersive than CONUS (12 members), as expected.

**Caveats / open items.**
- **Reliability curves on PRATEsfc thresholds are NOT in this notebook** — it implements only the
  spread–skill ratio. No Brier/BSS/CRPS or calibration (reliability) diagrams here. *If the
  reviewer specifically wants reliability diagrams, they still need to be produced* (note the
  event-skill notebook does compute gridpoint Brier/BSS — see accumulation section — but not a
  binned reliability curve).
- **Threshold inconsistency to fix before quoting:** the executed mask is ensemble mean > **0.1**
  mm/day, while figure titles/comments say "> 0.5 mm/day". Reconcile before citing the threshold.
- Extreme-bin SSR (100+ mm/day) rests on small samples with wide CIs — don't over-interpret 1.4.

---

## R1 major — Multi-day accumulation / temporal correlation (flood relevance)

**Ask.** PP accumulation test: locate events on ~25 km, validate on ~3 km. Well-resolved
(AR/orographic, positive control) vs poorly-resolved (training MCS). Per-member time-summed
accumulation, peak same-cell metric, X-SHiELD percentile within ensemble; escalate members where
the tail needs it.

This comment has the most evidence, from **three complementary analyses**. All are **HiRO-PP**
(perfect-prognosis, upper bound). Lead with the distribution-level result; use the event-level work
as per-storm corroboration.

### (a) Distribution-level: CONUS-land 24-h vs 6-h exceedance distribution
**Source.** `notebooks/2026-08-26-conus-accumulation-hist.ipynb`; stored `scratch/daily_precip_hist.nc`,
`scratch/6h_precip_hist.nc`, `scratch/conus_2023_prate_percentiles.nc`. 12-member HiRO-PP vs X-SHiELD, CONUS 2023,
land only (`land_frac > 0`). Percentiles from shared-histogram CDF inversion (robust in the tail;
`da.percentile` is unreliable on chunked dask and was avoided).

| percentile | 24-h target (mm/day) | 24-h HiRO-PP | ratio | 6-h ratio |
|---|---|---|---|---|
| 99.9th | 103.0 | 102.7 | 1.00 | 1.00 |
| 99.99th | 160.0 | 155.3 | 0.97 | 1.01 |
| 99.999th | 212.9 | 200.5 | 0.94 | 1.01 |
| 99.9999th | 296.8 | 248.9 | **0.84** | 1.04 |

- **10% undercount onset: 141 mm/day (5.6 in/day, ≈99.978th percentile)** — below this,
  exceedance frequencies match to within a few percent.
- Missed cells carry negligible water: volume above 175 mm/day = **0.1%** of wet-cell volume.
- **Decisive mechanism:** the 6-h snapshot tail is **faithful, if anything slightly heavy** (ratios
  1.00–1.04), while the 24-h tail undercounts — so the daily deficit is **lost temporal
  continuity**, not a snapshot-intensity deficit. Mechanism verified at the distribution level.

### (b) Event-level attribution: marginal deficit vs missing time-correlation
**Source.** `notebooks/2026-08-25-accumulation-undercount-attribution.ipynb`; stored
`scratch/event_attribution.zarr`. 1000-member HiRO-PP per event; at each event's most extreme 24-h
threshold, undercount R24 = target count / ensemble-mean count. A marginal correction forces each
member's 6-h distribution onto the target's; the surviving undercount is the temporal component.

| event | type | R24 | R24 after fixing marginals | temporal share |
|---|---|---|---|---|
| co-training-storms-20210605 | convective | 2.80 | 2.80 | ~100% |
| scus-frontal-20210301 | frontal | 1.95 | 1.94 | ~100% |
| scus-frontal-20220128 | frontal | 2.20 | 1.28 | ~40% |
| wi-training-storm-20210713 | convective | 1.92 | 1.38 | ~57% |

Fixing snapshot intensities does **not** fix the undercount in any event → missing time-correlation
is real and usually dominant. All four undercount by ≥1.9×, conservatively (too few extreme cells,
never too many); the target is more extreme than 88–99% of members.

### (c) Event-level skill: FSS / Brier / severity / member-vs-member envelope
**Source.** `notebooks/2026-08-20-temporal-accumulation-extremes.ipynb`; stored
`scratch/event_metrics.zarr`. 1000-member HiRO-PP, 5 CONUS events, 24-h accumulation (4×6-h rolling mean),
per-event thresholds set from each event's target peak.

*(Numbers below re-extracted directly from `scratch/event_metrics.zarr`, the current re-run — the top
thresholds were lowered from the earlier draft so every metric is populated; e.g. scus-0208's top
threshold is now 125 mm/day, and the degenerate scus-0208 @150 case no longer exists.)*

- At each event's **low/mid threshold** (operationally meaningful regime): pooled FSS at ~10 km
  (neighborhood 3) is 0.64–0.89 at the lowest threshold and 0.48–0.84 at the mid threshold —
  gridscale-useful, frontal and convective alike. Skill degrades monotonically as the threshold
  rarifies (FSS at the top threshold falls to 0.14–0.41 at 10 km and recovers only at coarser
  neighborhoods) — expected "placement limited to the driving scale," not a failure.
- **Severity commensurate:** exceedance-cell counts at peak time bracket the target at populated
  thresholds (e.g. scus-0301 @150: target 4711 vs ensemble-mean 4672, target inside the 2.5–97.5%
  band [4190, 5179]; scus-0128 @75: 8838 vs 9630), with mild under-generation only at each event's
  extreme top threshold (e.g. scus-0128 @175: target 596 vs ensemble-mean 271; scus-0301 @250: 422
  vs 216). The under-generation is conservative and confined to the rarest threshold.
- **Placement calibration — the strongest "not a defect" result (now computed):** the
  member-vs-target FSS falls **inside** the member-vs-member (intrinsic downscaling spread)
  envelope in **72 of 75** (event × threshold × neighborhood) cases. The three exceptions are all
  wi-training at its lowest threshold (75 mm/day) for neighborhoods ≥17 grid points, where the
  target sits *marginally below* the envelope (e.g. 0.878 vs a member-vs-member 5th percentile of
  0.879) — a fractional gap, in the systematic-defect direction but negligible in size. In the
  other 72 cases the residual placement error is statistically indistinguishable from the
  ensemble's own internal spread — the target looks like another draw.

**Companion (mechanism, not yet run).** `notebooks/2026-08-28-xshield-decorrelation-timescale.ipynb`
is designed to measure how far past 6 h the discarded fine-scale continuity extends (diurnal
climatology removed, conditioned on the coarse state). **This notebook is currently unexecuted — it
contains no computed decorrelation timescale or autocorrelation numbers.** Do not cite numbers from
it until it is run. Its stated design gives ρ(k) as an *upper bound* on the persistence HiRO misses
(it conditions on coarse precip only, not the full coarse state), and 6 h is the finest resolvable
lag (target is instantaneous snapshots at 0/6/12/18 UTC).

**Reconciliation (read before writing — the analyses agree, with one nuance).** Distribution-level
(a) and event-level (b) agree on the dominant conclusion: temporal decorrelation drives the 24-h
undercount. The one update: (b) reports a snapshot-level marginal deficit as a secondary cause for
two events (scus-0128, wi-training), but at the CONUS-land aggregate (a) there is **no snapshot
deficit** — the 6-h tail is faithful to slightly heavy. So those per-event marginal components are
**local/rarity-matched effects, not a distribution-wide snapshot bias on land**. Lead with (a); the
distribution-level story is cleaner (on land, essentially *all* of the daily deficit is temporal
continuity). *Open item:* the manuscript's Fig. 2 may show a snapshot tail deficit — if so it is
global/ocean-inclusive, a different scope than this land-only result; state the scope difference
rather than asserting an unqualified "the 6-h tail is faithful."

**Caveats.** All perfect-prognosis (upper bound; real forecasting adds coarse-input error). Biased
*low* is the dangerous direction for flood warning — sell the bias as *characterized, quantified,
and mechanistically understood* (correctable via temporally-correlated sampling), not as
reassurance. Deepest tail (≥250 mm/day) is Poisson-noisy — the extreme-threshold counts above rest
on small samples; report with uncertainty. (The earlier degenerate scus-0208 @150 case has been
removed by lowering that event's top threshold to 125 mm/day.)

**Suggested wording.** Over CONUS land in 2023, HiRO-PP reproduces the daily-precipitation
exceedance distribution to within a few percent up to ~5.6 in/day (≈99.98th percentile) —
essentially the full range of flood-producing rainfall days — with the residual undercount confined
to the most extreme totals (0.84× at the 99.9999th percentile, ~12 in/day), where the missed cells
contribute ~0.1% of total precipitation volume. Because the native 6-h snapshot tail is faithful
(if anything slightly heavy), this daily shortfall is not a snapshot-intensity deficit but a
consequence of temporal continuity: HiRO conditions each 6-h field on the coarse state
independently in time, so the most extreme daily totals — which require heavy rain to persist at a
location across the day — are damped. Event-scale analysis of five storms corroborates this: the
ensemble is gridscale-skillful (FSS 0.6–0.9 at ~10 km) and calibrated at operationally meaningful
thresholds, its exceedance-cell counts bracket the target, and its placement error is
indistinguishable from intrinsic downscaling spread; only the single most extreme threshold per
event undercounts, and it does so conservatively. The bias is conservative, quantified, and
mechanistically understood — an addressable limitation of the current (conditionally independent)
sampling scheme rather than evidence that the approach is unsuitable for flood-relevant
applications (noting these are perfect-prognosis, input-error-free skill estimates).

---

## R1 major — Regional / orographic (>2000 m) precipitation histograms

**Ask.** >2000 m, Fig 2-style histograms for Andes, Alps, Himalayas + existing CONUS and Maritime
Continent. HiRO-PP primary; HiRO-ACE optional overlay. Bounding boxes split into elevation bands.

**Source.** `notebooks/2026-07-21-region-histograms.ipynb`; stored `scratch/hiro_pp_global_2000m_stats.nc`,
`scratch/target_global_2000m_stats.nc`, `scratch/global_combined_2000m_stats.nc`, `scratch/maritime_hist.npz`,
`results_downloads/hist_conus.npz`. Config: 2023 full year, 6-hourly `PRATEsfc` (mm/day) on the 3 km
refined grid. Elevation from X-SHiELD static `HGTsfc`, mask `HGTsfc > 2000 m`, no regridding.
Histograms are raw counts over 79 log bins (1–1995 mm/day).

> **Scope gap — the ask is only partly implemented; flag before responding.** This notebook does
> **not** produce the per-region breakdown as posed: there are **no separate Andes / Alps /
> Himalayas bounding boxes and no multiple elevation bands** — only a *single global >2000 m mask*.
> CONUS and Maritime Continent are whole-region (no elevation mask), so not directly comparable to
> the high-terrain panel. Also, HiRO-PP >2000 m stats are computed and saved but the *plotted*
> high-terrain figure uses **HiRO-ACE**, not the requested HiRO-PP primary. To answer the reviewer
> literally, the notebook needs per-region boxes × elevation bands added (the machinery — mask +
> histogram + CDF percentiles — is all in place; it just needs to loop over region boxes).

**Numbers as computed — global >2000 m tail percentiles (mm/day), 6-h rates:**

| percentile | X-SHiELD target | HiRO-ACE | HiRO-PP |
|---|---|---|---|
| 99th | 52.7 | 80.4 | 85.3 |
| 99.99th | 211.1 | 252.3 | 270.2 |
| 99.9999th | 445.9 | 506.8 | 541.0 |

> **⚠ These numbers are confounded — do NOT report the apparent over-prediction.** The high-terrain
> comparison is invalid as computed: cell 14 masks the **full global** target by elevation only
> (`target.where(mask2000)`, no latitude restriction), whereas the model fields (HiRO-ACE, HiRO-PP)
> are NaN outside 65S–65N. So the target's >2000 m population includes the Antarctic and Greenland
> ice-sheet plateaus (vast, very-light-precip high terrain) that the models do not sample. Direct
> evidence: the target has **681M** high-terrain wet samples vs **198M** (HiRO-ACE) / **211M**
> (HiRO-PP) — a 3.4× population mismatch. The light polar-plateau cells drag the *target*
> percentiles down, manufacturing the apparent model over-prediction. **The two fields sample
> different geography; the ratio is not a model result.** This must be re-run with the target
> restricted to the models' 65S–65N valid band (and ideally to the actual mountain regions) before
> any high-terrain conclusion is drawn.

- For Maritime Continent (whole-region, no elevation mask) the target tail is far heavier (99.99th
  ~803 mm/day) as expected for the tropics — a different regime from high terrain.

**Caveats / open items.** (1) The latitude-band confound above — fix first. (2) Per-region
orographic panels (Andes/Alps/Himalayas) and elevation *bands* are **not** produced — only a single
global >2000 m mask, and the plotted high-terrain figure uses HiRO-ACE, not the requested HiRO-PP
primary. The mask + histogram + CDF-percentile machinery is in place; it needs a loop over
per-region boxes with matched latitudes. (3) HiRO-PP >2000 m stats come from a notebook cell path
the extraction flagged as not fully self-contained (`hiro_pp_reduced_ds` referencing a pre-existing
variable) — its provenance is less verified than the target/HiRO-ACE files; re-run cleanly.
(4) >2000 m percentiles are from CDF-inversion of 79 log bins (extreme tail bin-quantized);
CONUS/Maritime use exact `np.percentile`. (5) Percentile coord is mislabeled `100.0` for the
99.9999th. These are 6-h instantaneous rates, not accumulations.

**Bottom line for this comment.** The regional/orographic analysis is **not yet in a reportable
state.** The reviewer's requested deliverable (per-region Andes/Alps/Himalayas histograms with
elevation bands, HiRO-PP primary) has not been built, and the one high-terrain comparison that does
exist is confounded by a latitude-band mismatch. Recommend re-running before drafting this part of
the response.

---

## Open items summary (to resolve before submitting the response)

1. **Reliability diagrams** on PRATEsfc thresholds were requested but not produced (only the
   spread–skill ratio exists). Decide whether to add them or point to the event-level Brier/BSS.
2. **Spread–skill mask threshold** is 0.1 mm/day in code vs "0.5 mm/day" in labels — reconcile.
3. **Regional/orographic histograms not reportable yet** — two problems: (a) the existing global
   >2000 m comparison is confounded (target includes polar-plateau high terrain the models don't
   cover; 3.4× population mismatch) and must be re-run with matched 65S–65N latitudes; (b) the
   requested per-region Andes/Alps/Himalayas boxes × elevation bands, HiRO-PP primary, are not
   built at all.
4. **Decorrelation-timescale notebook is unexecuted** — no numbers yet; run it before citing any τ.
5. **Fig. 2 scope:** confirm what the manuscript's Fig. 2 histogram plots (global? ocean-inclusive?)
   so the "6-h snapshot tail is faithful" claim is stated with the correct scope. (Manuscript
   source is not in this repo, so this could not be checked here.)

