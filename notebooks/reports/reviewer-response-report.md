# Reviewer response evidence report — HiRO manuscript (R1 major comments)

_Generated: 2026-08-29 00:51 (from source notebook run / last edit)_

**Compiled:** 2026-08-29; **updated 2026-08-30** (decorrelation-timescale executed + variance bridge;
interpolated-fields/bicubic baseline on global histogram + power spectrum; Fig. 2 scope resolved);
**updated 2026-08-31** (regional/orographic histograms resolved — confound fixed + per-region
Andes/Alps/Himalayas × elevation-band panels built, HiRO-PP primary);
**updated 2026-09-01** (regional design superseded: elevation bands dropped for pooled >2 km per
region + West Coast ranges box added, percentile-coord bug fixed; Fig-2 300–700 mm/day band-count
check added; SSR merged-row value verified; ERA5 / pre-training-source section added).
Organized by reviewer comment. Each section gives: the ask, the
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

## R1 — Source of ACE2S regional biases: ERA5 vs X-SHiELD (pre-training hypothesis)

**Ask.** Do the ACE2S regional biases (Fig. 6) align with the ERA5−X-SHiELD differences — i.e. are
they residual ERA5 pre-training — or do they come from another source? Add a Fig.-6-style ERA5 panel
to the SI.

**Source.** `notebooks/2026-07-20-hiro-ace2s-bias-decomposition.ipynb`, "ACE2S vs. ERA5 biases"
cells (ERA5 from `gs://vcm-ml-intermediate/2026-08-13-era5-1deg-8layer-1940-2025.zarr`). Config:
**2014–2023** time-mean `PRATEsfc` (mm/day) on the ~1°/100 km grid; ACE2S **single member** and
ERA5 each differenced against coarsened X-SHiELD. **Global domain, unweighted** (manuscript
convention, matching Fig. 6) — a cos-lat-weighted check was run and differs little. Response
figures: R2 (two-panel bias maps), R3 (gridpoint hexbin with 1:1 and regression lines).

**Headline numbers (2014–2023, global):**

| quantity | unweighted (quoted) | cos-lat weighted (check) |
|---|---|---|
| RMS ERA5 − X-SHiELD | 0.73 mm/day | 0.755 |
| RMS ACE2S − X-SHiELD | 0.24 mm/day | 0.249 |
| gridpoint correlation (ERA5 bias, ACE2S bias) | **0.07** | — |
| regression slope, ACE2S bias on ERA5 bias | 0.025 | 0.023 |

(The correlation was 0.07 over 65S–65N as well — domain choice does not move it.)

**Conclusions.**
- **Pre-training is not the source of the ACE2S bias pattern.** If it were residual ERA5
  climatology, the ACE2S bias would project onto the ERA5−X-SHiELD difference; the gridpoint
  correlation is 0.07 and the regression slope ~0.02 — essentially no projection.
- **Fine-tuning did its job on amplitude:** the ERA5−X-SHiELD difference is ~3× the ACE2S bias
  (0.73 vs 0.24), i.e. fine-tuning moved the model most of the way from ERA5's precipitation
  climate to X-SHiELD's. Keep this as a *separate* point from the pattern argument (amplitude
  difference does not by itself show unrelatedness).

**Caveats / consistency traps.**
- **0.24 ≠ 0.80.** This is the 2014–2023 single-member time-mean bias; the R1 #1 section quotes the
  2023 single-year bias (0.80). Both are right — interannual variability averages down over 10 yr —
  but state the period wherever either number appears (the R2 caption carries a note pointing at
  Table R1).
- **Do not name the alternative cause.** The reviewer asked pre-training vs other; the evidence
  discriminates that and nothing more. Speculating (e.g. "short fine-tuning dataset") invites an
  ablation request. (Internal-variability evidence exists — see R1 #1 noise context — but the
  decision was not to carry the noise argument into the tuning question.)
- **Figure R3 line convention:** the current plot draws the cos-lat-*weighted* regression line
  alongside an *unweighted* correlation. Slopes are 0.025 vs 0.023 so it is immaterial, but for a
  single stated convention plot the unweighted fit (or label the line explicitly as weighted).
  Earlier version drew y = r·x, which was neither the correlation nor the regression — fixed.
- **Provenance:** the two-panel maps cell (ERA5/ACE2S RMS titles) has `execution_count: null` in the
  saved notebook — its figure is from an earlier run; re-run before the SI figure is finalized.

**Suggested wording (already in the user's draft, in their words):** ERA5 and ACE2S 2014–2023 biases
against X-SHiELD are spatially unrelated (gridpoint r = 0.07; regression slope ≈ 0.02) and ERA5's
differences are ~3× larger in amplitude — so the ACE2S regional bias is not a residual of ERA5
pre-training, though local lingering influences cannot be excluded.

---

## R1 major — Spread–skill ratio for HiRO-PP

**Ask (verbatim).** "Spread-Skill Ratio: To demonstrate the reliability of HiRO, please evaluate
and report the spread-skill ratio of HiRO-PP." The named deliverable is the SSR; "to demonstrate
the reliability" is the motivation, not a request for reliability diagrams (see caveats).

**Source.** `notebooks/2026-07-21-spread-skill-plots.ipynb`. Config: **HiRO-PP**, 2023 full year,
`PRATEsfc` (mm/day) vs X-SHiELD target on the refined grid. CONUS (`conus_val_2023`, 12 members)
and Maritime Continent (`MaritimeContinent_2023`, 4 members). Stored:
`results_downloads/conus_ssr_1d_results.nc`, `maritime_ssr_1d_results.nc`.

**Metric.** Per (gridpoint, time): ensemble mean, unbiased across-member spread (std, ddof=1), and
squared error of the mean. Samples binned by ensemble spread (log bins) and pooled per region.
Raw SSR = spread / RMSE(ens mean). We report the **finite-ensemble-corrected SSR**, in which the
spread is inflated by √((M+1)/M) before dividing by RMSE, so a perfectly calibrated ensemble sits
at **1.0** for any M (equivalently, raw SSR compared to its calibrated target √(M/(M+1)) = 0.961
for M=12, 0.894 for M=4). Samples masked to ensemble mean > **0.1 mm/day** (wet-point threshold).

**Headline numbers — finite-ensemble-corrected SSR by spread bin (calibrated ideal = 1.0):**

| spread bin (mm/day) | CONUS SSR (M=12) | Maritime SSR (M=4) |
|---|---|---|
| total (pooled) | 1.02 | 0.97 |
| 0.1–1 | 0.36 | 0.09 |
| 1–10 | 0.74 | 0.37 |
| 10–100 | 1.04 | 0.96 |
| 100–∞ | 1.43 | 1.58 |

**Merged-row check (verified 2026-09-01, from the stored `*_ssr_1d_results.nc` bins):** pooling the
0.1–1 and 1–10 bins (count-weighted in spread²/RMSE²) gives a corrected SSR of **0.73 (CONUS) /
0.35 (Maritime)** for a single "0.1–10" row — so a response table that merges those rows with these
values is legitimate (the error-weighted pooling is dominated by the 1–10 bin).

**Conclusions.**
- **Aggregate calibration is excellent:** CONUS total 1.02, Maritime 0.97 — both within a few
  percent of the calibrated ideal of 1.0.
- The ensemble is **under-dispersive at light precip** (SSR ≪ 1 in the 0.1–1 and 1–10 mm/day
  bins) — spread underestimates error where the signal is weak.
- **Well calibrated at heavy rain (10–100 mm/day):** SSR ≈ 1.04 (CONUS), 0.96 (Maritime) — the
  operationally important intensity range sits essentially on the ideal.
- Mildly **over-dispersive at the most extreme events** (100+ mm/day, SSR 1.43/1.58), on small
  samples (CONUS N≈5.7e5, Maritime N≈1.3e7 vs ~1e9 total) with wide CIs — don't over-interpret.
- Maritime (4 members) tracks the ideal about as well as CONUS once the finite-ensemble
  correction is applied; its larger raw deficit was the M=4 correction, not miscalibration.

**Caveats / open items.**
- **Reliability diagrams are not required and not produced.** The reviewer named the SSR; the
  motivation clause ("to demonstrate the reliability") does not ask for calibration/reliability
  curves. If they later push for one, the event-skill notebook already computes gridpoint
  Brier/BSS (see accumulation section) — a binned reliability curve could be added there without
  new data.
- **Threshold reconciled:** the executed mask is ensemble mean > 0.1 mm/day. The stale "> 0.5
  mm/day" figure titles/comments have been corrected to 0.1 in the notebook. (0.1 mm/day is our
  wet-point threshold; the reviewer specified none.)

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

- **10% undercount onset: 141 mm/day (5.6 in/day, ≈99.978th percentile)** — below this, *cumulative*
  exceedance frequencies (cell-days at or above T) match to within a few percent.
- **Per-intensity view** (differential — counts *in* a 25 mm/day band, "can HiRO produce events of
  this intensity?"): perfect to ~6 in/day, then **0.94 / 0.77 / 0.73 / 0.66** at 6.4 / 7.4 / 8.4 / 9.4
  in/day, **~half** by 10 in/day, **order of magnitude** by 12 in/day. This reads less severe at a
  given intensity than the cumulative ratio (e.g. 0.66 at 225–250 mm/day vs 0.28 cumulative >250) — the
  two diverge ~2× in the tail, so state which one a number is. Cumulative = "how many total exceedances
  are missing"; per-intensity = "can it generate an event of this magnitude".
- Missed cells carry negligible water: volume above 175 mm/day = **0.1%** of wet-cell volume.
- **Event typology of the target's deepest tail (2026-09-03, `2026-09-03-find-most-extreme-conus.ipynb`,
  events inspected by the user in the visualizer).** All CONUS-land cell-days with daily mean
  > 275 mm/day in 2023 — **160 cell-days** (91 above 295 mm/day ≈ the target 99.9999th, 296.8) —
  come from the same **four events**:
  2023-01-26 and 2023-02-05, two sustained atmospheric-river episodes over the Olympic/Cascade ranges
  (~10 cell-days combined; AR persisted over all four 6-h steps); 2023-05-06, a slow-moving springtime
  cutoff low over northern Mexico / south Texas regenerating convection over the same area (~80 of the
  91 cell-days; cluster sits near the Sierra Madre Oriental, so a terrain component is possible);
  2023-08-18, a weak coastal circulation ("failed hurricane") on the Mexican Gulf coast repeating
  convection in place (single cell). **Reading:** the convective cases are textbook
  persistence-not-carried-by-the-coarse-state (the mechanism paragraph). The AR cases do *not* cleanly
  separate temporal-independence from a HiRO placement issue: with persistent coarse forcing, a daily
  deficit arises either from the fine-scale peak jittering between independent draws (consistent with
  the orographic-West residual persistence ρ₁≈0.37) or from each snapshot's orographic maximum being
  weak/displaced (a HiRO issue; cf. `align-corners-patch-size-orographic-bias.md` — the CONUS PP domain
  is far larger than the 16×16 training patch). **Diagnostic not yet run:** compare HiRO-PP per-6-h
  maximum intensity and location vs target on the two AR days. Until then, do not assert the AR cases
  are "not a correlation issue." For the response: quote the typology as the concrete "small fraction,
  serious impact" — four events / 91 cell-days in a year — and acknowledge two possible contributing
  mechanisms rather than one.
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

### (d) Mechanism: fine-scale decorrelation timescale — the discarded persistence, sized
**Source.** `notebooks/2026-08-28-xshield-decorrelation-timescale.ipynb`; stored
`scratch/xshield_decorrelation.nc`, `scratch/residual.zarr`. Full detail in
`notebooks/reports/xshield-decorrelation-timescale-summary.md`. **Now executed.** X-SHiELD `PRATEsfc`
over a CONUS box, 2023; measures `ρ(k)` = autocorrelation of the coarse-conditional fine-scale
residual `R = (P'−E[P'|C])/std(P'|C)` at lags k = 6…48 h. `ρ(k)` **upper-bounds** the persistence HiRO
misses (it conditions on coarse precip only, not the full coarse state); 6 h is the finest resolvable
lag.

| lag (h) | ρ (all wet) | ρ (heavy, C>50) |
|---|---|---|
| 6 | **0.178** | 0.141 |
| 12 | 0.073 | 0.072 |
| 24 | 0.067 | 0.059 |
| 48 | 0.056 | 0.062 |

- **The fine residual decorrelates in <6 h** (ρ at the first lag is already well below 1/e=0.368), so
  drawing fine detail independently each 6 h is well justified for the bulk of the field — consistent
  with the faithful 6-h snapshot distribution in (a). The flat 12–48 h tail (~0.055) is a **floor**
  from the un-removed seasonal cycle, not a slow decay; quote **net-of-floor ρ₁ ≈ 0.13**.
- **The persistence is quantitatively the right size to explain the daily deficit.** A daily total is a
  4×6-h mean; for a standardized residual the accumulation-variance inflation of truth (with these ρ)
  vs HiRO (ρ=0) is `[4 + 2(3ρ₁+2ρ₂+ρ₃)]/4`, giving a **std ratio 1.17 (raw) / 1.10 (net of floor)** —
  against the **observed ~1.19 extreme-tail deficit** (296.8/248.9 at the 99.9999th, CONUS land). So
  the small (<6 h) discarded persistence accounts, to order of magnitude, for the entire daily
  undercount. Report as a **scaling consistency check, not a derivation** (Gaussian variance argument
  applied to a far tail). This removes the apparent contradiction between "persistence is small" and
  "lost persistence causes the deficit" — both hold, and are consistent.
- **Regional prediction (not yet a finding):** West/orographic residuals persist longest (ρ₁=0.37, τ≈6h;
  implied daily std ratio ~1.39) vs convective ~1.12 → the deficit should concentrate in terrain-locked
  precip. The accumulation notebook (a) was **not** region-stratified, so state this as a testable
  prediction, and note the heavy stratum shows slightly *less* persistence (cuts against a naive
  "extremes persist longest").
- **Provenance caveat:** in the saved notebook the Stage-1 residual build has `execution_count: null`;
  Stage-2 ρ numbers come from a `residual.zarr` whose build is not in the execution record (Stage-2
  arithmetic is verified against `np.corrcoef`). Re-run Stage 1 cleanly before manuscript use. The
  continuity-free accumulation-floor cell is **unexecuted** — running it is the direct `true ≥ HiRO ≥
  floor` test and the recommended next run.

**Reconciliation (read before writing — the analyses agree, with one nuance).** Distribution-level
(a) and event-level (b) agree on the dominant conclusion: temporal decorrelation drives the 24-h
undercount. The one update: (b) reports a snapshot-level marginal deficit as a secondary cause for
two events (scus-0128, wi-training), but at the CONUS-land aggregate (a) there is **no snapshot
deficit** — the 6-h tail is faithful to slightly heavy. So those per-event marginal components are
**local/rarity-matched effects, not a distribution-wide snapshot bias on land**. Lead with (a); the
distribution-level story is cleaner (on land, essentially *all* of the daily deficit is temporal
continuity). **Scope resolved (was open):** the manuscript's Fig. 2 global 6-h histogram **does** show
a snapshot tail deficit — HiRO-PP reaches only **90.6% / 85.1%** of the target 99.99th / 99.9999th
percentile (see the histogram section below), whereas CONUS **land** 6-h is faithful (1.00–1.04). Same
field, same 6-h instantaneous rates, different domain: the global deficit is **ocean-inclusive**. So
scope every "the 6-h snapshot tail is faithful" claim explicitly to **CONUS land** — do not state it
unqualified globally.

**Fig-2 band-count check (verified 2026-09-01, from `global_histograms_2023_updated.npz`) — do not
cite Fig 2 as showing near-exact counts at CONUS-extreme intensities.** The global 6-h count ratios
(HiRO-PP / target) in the 300–400 / 400–500 / 500–600 / 600–700 mm/day bands are **0.74 / 0.62 /
0.52 / 0.44** (0.70 pooled over 300–700; HiRO-ACE 0.53 pooled). The Fig-2 lines only *look*
coincident there because of the log-y axis — a 30–50 % count deficit is invisible at that scale.
The faithful-6-h-extremes claim rests on the CONUS-land histograms alone.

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

## R1 major — Regional / orographic (>2 km) precipitation histograms

**Ask.** >2000 m, Fig 2-style histograms for named mountain regions (reviewer cited Switzerland,
Sierra Nevada, Sierra Madre, Himalayas). HiRO-PP primary; HiRO-ACE overlay.

**Status: RESOLVED — design updated 2026-09-01.** The elevation-band panels of the earlier draft
were **superseded**: each region is now a single pooled `HGTsfc > 2 km` mask, and a fourth region
(**West Coast ranges** — Sierra Nevada + Sierra Madre Occidental) was added. Pooling concentrates
the samples (the banded Alps cells were empty at 3–4/4+ km). Full detail in
`notebooks/reports/region-orographic-histogram-summary.md`. Stale banded artifacts
(`scratch/region_orographic_stats.nc`, `pngs/region_orographic_histograms.png`) remain on disk —
do not quote from them.

**Source.** `notebooks/2026-07-21-region-histograms.ipynb`; stored (in `notebooks/scratch/`)
`hiro_pp_global_2000m_hist_revisions.nc`, `target_global_2000m_stats_revision.nc`,
`global_combined_2000m_stats_revisions.nc` (footprint-matched global >2000 m),
`region_orographic_gt2km_stats.nc` + `region_gt2km_intensity_ratios.csv` (per-region pooled >2 km,
2026-09-01; `pct` coord verified `[99, 99.99, 99.9999]` after an earlier stale-`100.0` label bug);
figures `pngs/region_orographic_total_gt2km.png`, `pngs/region_orographic_boxes_map.png`.
Config: 2023 full year, 6-hourly `PRATEsfc` (mm/day) on the 3 km refined grid; elevation from static
`HGTsfc`; histogram-derived percentiles over 79 log bins (1–1995 mm/day). **HiRO-PP primary.**

**Confound fixed (unchanged).** The earlier global >2000 m target was masked by elevation only (full
global), counting Antarctic/Greenland ice-sheet plateaus the models never sample — a 3.4× population
mismatch (681M vs ~200M) that dragged the target percentiles down and manufactured a spurious
over-prediction. Restricting the target to the models' finite-data footprint before masking makes the
three >2000 m populations comparable: **target 209.1M / HiRO-PP 211.1M / HiRO-ACE 198.0M** wet samples.

**Global >2000 m tail — the apparent over-prediction is gone (mm/day, 6-h rates):**

| percentile | X-SHiELD target | HiRO-ACE | HiRO-PP | HiRO-PP / target | HiRO-ACE / target |
|---|---|---|---|---|---|
| 99th | 85.8 | 80.4 | 85.3 | 0.99 | 0.94 |
| 99.99th | 261.3 | 252.3 | 270.2 | 1.03 | 0.97 |
| 99.9999th | 571.3 | 506.8 | 541.0 | **0.95** | **0.89** |

With matched populations the direction flips: HiRO no longer over-predicts high terrain; it tracks the
target within ~10 %, running slightly *under* at the deepest tail. These ~209M matched wet counts
support the deep tail, so the 99.9999th claim belongs to this global panel, **not** the per-region
tables (see gate below).

**Per-region pooled >2 km ratios (model percentile / target percentile):**

| region | model | 99th | 99.99th | 99.9999th (gated) |
|---|---|---|---|---|
| Andes | HiRO-PP | 1.00 | **1.05** | (1.08) |
| Andes | HiRO-ACE | 0.95 | 0.97 | (0.92) |
| Alps | HiRO-PP | 1.04 | **1.03** | (1.08) |
| Alps | HiRO-ACE | 0.89 | 0.81 | (1.17) |
| Himalayas | HiRO-PP | 0.99 | **0.99** | (0.90) |
| Himalayas | HiRO-ACE | 0.97 | 0.93 | (0.85) |
| West Coast ranges | HiRO-PP | 0.93 | **0.96** | (1.10) |
| West Coast ranges | HiRO-ACE | 0.82 | 0.91 | (0.88) |

Boxes: Andes lat(−55, 12) lon(280, 296); Alps lat(43, 48) lon(5, 16); Himalayas lat(26, 38)
lon(71, 101); West Coast ranges lat(18, 43) lon(233, 256). Within each box's >2 km mask all three
fields share the **same 3 km cells**, so the latitude confound cannot recur.

**Reading.** HiRO-PP matches the per-region 99.99th intensity **within 5 % in all four regions**
(0.96–1.05) — no systematic over- or under-prediction over high terrain. HiRO-ACE runs 3–19 % low
(0.81–0.97 at the 99.99th), with the Alps weakest (0.81) — consistent with the ACE2S regional bias
pattern (Fig. 6), which supports the response sentence attributing HiRO-ACE/HiRO-PP divergence to
coarse-input error.

**Sample-count gate (expected target wet samples above each percentile).** Above the 99.99th:
Andes ~3,900 / Alps ~220 / Himalayas ~7,000 / West Coast ~1,130 — **all quotable**. Above the
99.9999th: Andes **~39** / Alps **~2** / Himalayas **~70** / West Coast **~11** — Andes/Himalayas
marginal (quote only with an explicit small-sample caveat), **Alps and West Coast unquotable** (the
HiRO-ACE Alps "1.17" rests on ~2 target samples). The deep tail lives in the global panel. Verified
2026-09-01: the 99.9999th values are genuinely CDF-interpolated (below each region's last populated
bin), not pinned to the sample max — the gate is about sampling, not computation.

**Consistency with R1 #4 (histogram/bicubic).** Over high terrain HiRO-PP reaches 0.95 (HiRO-ACE 0.89)
of the target 99.9999th — *better* than the global ocean-inclusive 0.85 / 0.81. High terrain is **not**
a weak spot; the corrected result is consistent with (same sign, milder than) the snapshot-deficit
story, not contradictory. Say this to avoid appearing self-contradictory across sections.

**Caveats.** (1) **Deep tail per-region**: see the gate — global panel only (Andes/Himalayas at most
with explicit caveat). (2) **Footprint matched to HiRO-PP, not HiRO-ACE** on the *global* panel
(target vs PP ~1 %, vs ACE ~6 %); per-region populations are shared by construction. (3) **The
Himalayas box (71–101 E) includes the arid Tibetan Plateau interior** — ratio valid, label interpreted
physically. (4) **Quote ratios, not absolute mm/day**: percentiles use arithmetic bin centers on log
bins (bias identical for target and models, cancels in the ratio). (5) **Provenance** — the target
>2000 m build cell still has `execution_count: null` (its `.nc` is from an untracked 2026-08-30 run);
re-run it cleanly before manuscript use. The per-region gt2km build IS in the current execution
record. (6) Pooled histograms carry no spatial information — orthogonal to the `align_corners`
registration hypothesis (`align-corners-patch-size-orographic-bias.md`). For Maritime Continent
(whole-region, no elevation mask) the target tail is far heavier (99.99th ~803 mm/day) as expected
for the tropics — a different regime from high terrain.

**Suggested wording.** Restricting the target to the models' sampled footprint (excluding the polar
plateaus the downscaling never covers), HiRO-PP reproduces the >2000 m high-terrain precipitation
distribution to within ~10 % through the 99.9999th percentile (0.95× the target extreme), and over
the individual mountain regions the reviewer highlighted — the Andes, Alps, Himalayas, and the North
American West Coast ranges (Sierra Nevada / Sierra Madre) — HiRO-PP matches the target 99.99th
intensity to within 5 %. HiRO-ACE runs a few percent to ~20 % lower, with the largest deficit over
the Alps, consistent with the ACE2S regional biases of Fig. 6 rather than with the downscaling.
High terrain is if anything reproduced *better* than the global average, consistent with the small
ocean-inclusive snapshot deficit reported for the global histogram.

---

## R1 #4 — Interpolated (bicubic) baseline on the global histogram + power spectrum

**Ask.** Add the interpolated coarse input (bicubic-upsampled ACE2S/coarse field) as a baseline on the
global precipitation histogram **and** the zonal power spectrum, so the reader can see what downscaling
adds over naive interpolation.

**Source.** `notebooks/global-histogram-and-power-spectrum-2023.ipynb` (Fig. 2 histogram + zonal power
spectrum). Config: 2023, global, 6-h instantaneous `PRATEsfc` (mm/day). The bicubic-upsampled coarse
line ("Bicubic coarse input") is now plotted on both the histogram and the power-spectrum panel
(`loaded_hists["coarse_hist"]`, `loaded_ps["coarse_ps"]`).

**Headline numbers — global tail percentiles (mm/day), as % of X-SHiELD target:**

| percentile | HiRO-ACE (Combined) | HiRO-PP (Perfect) | Bicubic coarse |
|---|---|---|---|
| 99th | 101.4% | 101.1% | 81.9% |
| 99.99th | 85.5% | 90.6% | **53.4%** |
| 99.9999th | 81.3% | 85.1% | **49.0%** |

- **Bicubic loses ~half the extreme tail** (53% / 49% of target at 99.99th / 99.9999th), and on the
  power spectrum it has **no power at high wavenumbers** — the fine structure is simply absent. Both
  HiRO configs recover the great majority of the tail and the full spectrum. This is a clean, direct
  demonstration that HiRO *generates* fine-scale extremes rather than interpolating them.
- Note this global 6-h HiRO tail is itself ~9–15% short at the extreme (the ocean-inclusive snapshot
  deficit noted in the accumulation section) — a much smaller gap than bicubic's.

**Recommendation — main text, both panels.** This is the **null hypothesis for the paper's central
claim**, not a side control: one extra line on two existing Fig.-2-style panels costs no page space,
and it directly answers a reviewer ask. On the power spectrum it shows the missing high-wavenumber
power at a glance. A reviewer who requested it and finds it only in the supplement is likely to read
that as deflection. If page pressure forces a cut, keep it on the **power-spectrum** panel (where it is
most visually compelling) and move the histogram version to the supplement — but the preferred answer
is both, in the main text.

**Consistency note (avoid self-contradiction across sections).** R1 #1's bias decomposition says
bicubic "just recovers ACE2S at 100 km" and is "only informative at 3 km" — that is the *time-mean
bias* analysis (bicubic is a fine to the coarse mean). Here bicubic is being used as a *distribution /
spectrum* baseline, where it fails very differently (loses the tail and the high-wavenumber power).
Cross-reference the two so the response does not appear to dismiss bicubic in one section and lean on
it in another: they are consistent (bicubic conserves the coarse mean but cannot manufacture
fine-scale variance/extremes).

---

## Open items summary (to resolve before submitting the response)

1. **Reliability diagrams** on PRATEsfc thresholds were requested but not produced (only the
   spread–skill ratio exists). Decide whether to add them or point to the event-level Brier/BSS.
2. **Spread–skill mask threshold** is 0.1 mm/day in code vs "0.5 mm/day" in labels — reconcile.
3. **Regional/orographic histograms — RESOLVED (design updated 2026-09-01).** Elevation bands
   dropped for pooled >2 km per region; West Coast ranges box added; percentile-coord bug in the
   saved stats fixed (verified `[99, 99.99, 99.9999]`). HiRO-PP within 5 % of the target 99.99th in
   all four regions; deep tail carried by the footprint-matched global >2000 m panel (HiRO-PP 0.95×).
   See `region-orographic-histogram-summary.md`. Remaining: quote ratios (not absolute mm/day) and
   the 99.99th per-region column (per-region 99.9999th: Alps/West Coast unquotable, Andes/Himalayas
   only with a small-sample caveat); re-run the global >2000 m *target* build cell cleanly (still
   `execution_count: null`).
4. **Decorrelation-timescale notebook — DONE (with two follow-ups).** Executed: fine residual
   decorrelates <6 h, and the variance-scaling bridge shows that persistence is the right size for the
   daily deficit (see section (d)). Remaining: (i) Stage-1 residual build isn't in the saved execution
   record — re-run cleanly before manuscript use; (ii) run the unexecuted continuity-free
   accumulation-floor cell for the direct `true ≥ HiRO ≥ floor` test.
5. **Fig. 2 scope — RESOLVED.** The global 6-h histogram **does** show a snapshot tail deficit
   (HiRO-PP 90.6% / 85.1% of target at 99.99th / 99.9999th); it is **ocean-inclusive**, vs faithful on
   CONUS land. Scope every "6-h snapshot tail is faithful" statement to CONUS land.
6. **Interpolated-fields (bicubic) baseline — DONE; decide placement.** Added to the global histogram
   and power spectrum (R1 #4 section). Recommendation is main text on both panels; user leaning toward
   supplement — flagged as likely read as deflection since the reviewer explicitly asked. Decide.

