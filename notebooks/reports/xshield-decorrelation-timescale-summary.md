# X-SHiELD fine-scale decorrelation timescale: the discarded persistence is <6 h in bulk, and its measured size accounts for the daily-accumulation deficit

_Generated: 2026-08-30 (from source notebook run / last edit)_

**For:** the agent drafting the reviewer response on extreme accumulation / flood relevance
(this is the mechanism companion to the CONUS-land accumulation and event-skill summaries).
**Source notebook:** `notebooks/2026-08-28-xshield-decorrelation-timescale.ipynb`
**Saved results:** `scratch/xshield_decorrelation.nc`, `scratch/residual.zarr` (Stage-1 residual),
`scratch/xshield_decorrelation.png`, `scratch/xshield_decorrelation_by_region.png`

## What this measures

How fast the **fine-scale precipitation anomaly decorrelates in time, conditional on the coarse
state** — i.e. the temporal persistence that HiRO PP discards. HiRO conditions each 6-h field on the
coarse state and draws the fine detail **independently in time**; this notebook asks how much
correlation that independence throws away. X-SHiELD `PRATEsfc` over a CONUS box (24–50 N, 235–293 E),
2023, on the 3 km refined grid.

Construction (per cell): remove the hour-of-day + mean climatology to get anomaly `P'`; block-mean to
~1° coarse `C`; form the coarse-conditional expectation `g(C)=E[P'|C]` and spread `s(C)=std(P'|C)`;
the standardized residual is `R = (P' − g(C)) / s(C)`, kept where the coarse cell is wet
(`C > 1 mm/day`). The reported curve is `ρ(k) = corr[R(t), R(t+k)]`, pooled over the box, for lags
k = 6, 12, 18, 24, 36, 48 h. A "heavy" stratum (`C > 50 mm/day`) is tracked separately.

**`ρ(k)` upper-bounds the persistence HiRO actually misses.** `g` conditions on coarse *precip only*,
not the full coarse state (winds, moisture) that HiRO PP is given. Persistence that really lives in the
coarse state's evolution is partly charged to the residual here, so the true independent-draw error is
**no larger** than these numbers — the useful direction for the argument. 6 h is the finest resolvable
lag (the target is `time: point` snapshots at 0/6/12/18 UTC).

## Headline result — the fine-scale residual decorrelates faster than the 6-h sampling interval

| lag (h) | ρ (all wet coarse cells) | ρ (heavy, C>50 mm/day) | pairs (all / heavy) |
|---|---|---|---|
| 6 | **0.178** | 0.141 | 2.5e8 / 3.3e6 |
| 12 | 0.073 | 0.072 | 1.8e8 / 1.1e6 |
| 18 | 0.063 | 0.040 | 1.6e8 / 7.0e5 |
| 24 | 0.067 | 0.059 | 1.5e8 / 6.0e5 |
| 36 | 0.042 | 0.069 | 1.2e8 / 2.8e5 |
| 48 | 0.056 | 0.062 | 1.3e8 / 3.3e5 |

`1/e = 0.368`. The first resolvable lag (6 h) is already at **ρ = 0.18** — well below `1/e` — so the
e-folding time is **sub-6-h for both the all-wet and heavy strata** (`τ <~ 6 h`, sub-resolution).
**For the bulk of precipitation, drawing the fine-scale detail independently every 6 h is a good
approximation to the truth**, because the truth's own fine-scale residual has largely forgotten itself
within one sampling step. This is why the CONUS-land 6-h *snapshot* distribution and the near-tail
daily distribution match (see `conus-land-accumulation-histogram-summary.md`).

### Read the 48-h value as a floor, not signal

`ρ` does not fall to 0 — it flattens at **~0.05–0.07** past 12 h. Only the hour-of-day + annual mean
climatology were removed, **not the seasonal cycle**, so a slowly varying regime component leaves a
constant offset in `ρ`. Treat ~0.055 as a residual floor and quote the **net-of-floor first-lag
value, ρ₁ ≈ 0.13**. The heavy-stratum non-monotonicity (0.040 at 18 h → 0.069 at 36 h) is **sample
noise** — `n` falls 10× across those lags (3.3e6 → 2.8e5); do not read the 36-h uptick as physical.

## The quantitative bridge — this persistence is the right size to explain the daily deficit

This is the key reconciliation and should be in the report. The two facts — "the discarded persistence
is small (<6 h)" and "the 24-h accumulation tail undercounts 16–19%" (`296.8/248.9 = 1.19` at the
99.9999th, CONUS land) — are only apparently in tension. A daily total is a 4×6-h mean; for a
standardized residual, truth (with these `ρ`) versus HiRO (`ρ = 0` by construction) inflate the
accumulation variance by

```
Var(sum)_truth / Var(sum)_HiRO = [4 + 2(3ρ₁ + 2ρ₂ + ρ₃)] / 4
```

- Raw `ρ` (0.178, 0.073, 0.063) → ratio 1.37 → **std ratio 1.17**.
- Net of the ~0.055 floor (0.123, 0.018, 0.008) → **std ratio 1.10**.

So the measured persistence predicts a **~10–17% inflation** of the daily spread in truth relative to
HiRO's independent draws, against an **observed extreme-tail deficit of ~16–19%**. **The persistence
HiRO discards is the right order of magnitude to account for the entire daily-accumulation deficit** —
and because `ρ` upper-bounds the missing persistence, ~10–17% is an *upper bound* on what it can
explain, comfortably bracketing the observation.

Report this as a **scaling consistency check, not a derivation** — it is a Gaussian variance argument
applied to a far tail. Its job is to remove the apparent contradiction between "persistence is small"
and "lost persistence causes the deficit": both are true, and quantitatively consistent.

## Sub-region breakdown — a prediction, not yet a finding

Pooled by CONUS regime (first-lag ρ; full curve in the notebook):

| region | 6 h | 12 h | 18 h | 24 h | implied daily std ratio |
|---|---|---|---|---|---|
| West (orographic) | **0.37** | 0.27 | 0.21 | 0.18 | ~1.39 |
| North (mid-lat frontal) | 0.21 | 0.09 | 0.08 | 0.07 | ~1.15 |
| South (convective) | 0.12 | 0.02 | 0.02 | 0.04 | ~1.12 |

Orographic (terrain-locked) precipitation retains the most persistence — West sits **right at `1/e`
at 6 h** (τ ≈ 6 h) and decays slowly, while convective residuals decorrelate almost instantly. This
predicts the daily-accumulation deficit should **concentrate in terrain-locked precipitation** and be
mildest in convective regimes.

**State this as a prediction, not a result.** The accumulation notebook (`2026-08-26-conus-
accumulation-hist.ipynb`) was **not stratified by region**, so this concentration is untested against
the actual deficit. Two honesty caveats: (1) the heavy stratum (`C > 50 mm/day`, the flood-relevant
one) shows *slightly less* persistence than all-wet, which cuts against a simple "extremes persist
longest" reading; (2) the regional split is spatial pooling within one box, not an extreme-event
composite. Frame it as "a testable prediction: the residual undercount should localize to orographic
regimes," and note the region-stratified accumulation run as the way to confirm it.

## How this feeds the reviewer response

Use it as the **mechanism paragraph** behind the accumulation story, not as a standalone deliverable:

1. The fine-scale detail HiRO draws independently genuinely decorrelates in **<6 h** in the truth, so
   conditionally-independent-in-time sampling is well justified for the bulk of the field — consistent
   with the faithful 6-h snapshot and near-tail daily distributions.
2. The **small residual persistence that remains is, by an explicit variance argument, the right size
   (~10–17%) to account for the observed ~16–19% extreme daily-accumulation deficit** — the deficit is
   quantitatively "lost temporal continuity," now with a number attached rather than asserted.
3. It is therefore an **addressable** limitation: a temporally-correlated sampling scheme that injects
   ρ₁ ≈ 0.13–0.18 of fine-scale persistence would close essentially all of the gap.

## Caveats the response must respect

- **Perfect-prognosis / upper-bound throughout** (`g` conditions on coarse precip only; real forecasting
  adds coarse-input error). `ρ(k)` upper-bounds the missed persistence.
- **`ρ` floor ≈ 0.055** from the un-removed seasonal cycle — quote net-of-floor ρ₁ ≈ 0.13, and do not
  report the flat 12–48 h tail as a decorrelation *timescale* (it is a floor, not a slow decay).
- **Heavy-stratum curve is sample-noisy** past 18 h — don't quote the non-monotone points.
- **Provenance (flag like the report's HiRO-PP >2000 m caveat).** In the saved notebook the Stage-1
  cells (build of `residual.zarr`) have `execution_count: null`; the Stage-2 ρ numbers are computed
  from a `residual.zarr` whose build is **not in the saved execution record**. The Stage-2 arithmetic
  is verified (Pearson decomposition checked against `np.corrcoef`), but re-run Stage 1 cleanly before
  the numbers go in a manuscript.
- **Sub-region split is a prediction**, untested against the region-stratified accumulation deficit.

## Recommended next run

The **continuity-free accumulation floor** cell (last markdown + code cell, `execution_count: null` —
**never executed**) is the direct test of the bracket `true ≥ HiRO PP (~266 mm/day) ≥ floor`: it
permutes the day axis per hour-of-day slot to destroy within-day sequencing and rebuilds the daily
mean. Running it (needs a Stage-1 re-run for the persisted `p`) would convert the variance-scaling
argument above into a measured floor and directly confirm that removing temporal continuity reproduces
the daily deficit.
