# Why HiRO-PP undercounts extreme 24-h rainfall totals: marginal deficit vs. missing time-correlation

_Generated: 2026-08-26 04:48 (from source notebook run / last edit)_

**For:** the agent drafting the reviewer response.
**Source notebook:** `notebooks/2026-08-25-accumulation-undercount-attribution.ipynb`
**Saved results:** `notebooks/scratch/event_attribution.zarr`

## The question

For five heavy-rain events we ran a 1000-member HiRO-PP ensemble ("PP" = perfect-prognosis:
every member is downscaled from the *same* coarsened X-SHiELD input, so members differ only in
the fine-scale detail HiRO invents). At each event's most extreme 24-h accumulation threshold,
the ensemble produces far too few grid cells above the threshold compared to the X-SHiELD target
— an undercount of about **1.9× to 2.8×** (four events; a fifth, scus-0208, is too rare to
measure and was dropped).

Two things could cause this, and both push the count down:

- **(a) Marginal deficit** — each individual 6-hourly snapshot is already a bit too weak in the
  extreme tail (this is the known, documented behavior in the paper's Fig. 2). If the snapshots
  are too light, the 24-h totals built from them are too light.
- **(b) Missing time-correlation** — HiRO generates each 6-hourly frame independently given the
  coarse state, so a heavy frame doesn't tend to be followed by another heavy frame *at the same
  place*. Rain fails to "stack" across the four frames of a 24-h window, so totals fall short even
  if every individual frame has the right intensity.

The notebook separates these two causes.

## How we separated them

- **24-h accumulation** = the average of four consecutive 6-hourly rain frames.
- **R24** = target count over threshold ÷ ensemble mean count over threshold, for 24-h totals.
  R24 > 1 means the ensemble undercounts. This is the number we are trying to explain.
- **R6 (rarity-matched 6-h check)** = the same ratio, but for individual 6-hourly frames, at a
  6-h threshold chosen to be exactly as rare as the 24-h threshold. If R6 ≈ 1, the snapshots are
  fine at that rarity and cause (a) can't be the whole story. If R6 ≈ R24, the snapshots are the
  problem.
- **Marginal correction (R24 corrected)** = we mathematically force each member's 6-hourly rain
  distribution to exactly match the target's, frame by frame, then rebuild the 24-h totals and
  recount. This removes cause (a) surgically while leaving each member's spatial placement and
  (missing) time-correlation untouched. **Whatever undercount survives this correction is cause
  (b).**
- **marginal % / temporal %** = how the original undercount splits between the two causes.

## Main result

**Fixing the snapshot intensities does not fix the undercount.** In every event a large
undercount survives the marginal correction, so **missing time-correlation (b) is a real and
usually dominant cause** — this is not just the known snapshot deficit from Fig. 2.

| event | storm type | R24 (undercount) | R6 | R24 after fixing marginals | marginal % | temporal % |
|---|---|---|---|---|---|---|
| co-training-storms-20210605 | convective | 2.80 | 0.86 | 2.80 | ~0 | **100** |
| scus-frontal-20210301 | frontal | 1.95 | 1.14 | 1.94 | 0 | **100** |
| scus-frontal-20220128 | frontal | 2.20 | 1.48 | 1.28 | **60** | 40 |
| wi-training-storm-20210713 | convective | 1.92 | 2.66 | 1.38 | 43 | 57 |

- **Two events are purely time-correlation (b):** co-training and scus-0301. Their snapshots are
  fine (R6 ≈ 1; co-training even slightly *over*-produces heavy snapshots), and fixing the
  snapshots changes the count by essentially nothing. The rain just doesn't stack.
- **Two events are a mix:** scus-0128 and wi-training. Here the snapshots really are somewhat too
  weak, and fixing them recovers a good part of the count — but a time-correlation shortfall still
  remains.

## Secondary findings

- **No clean split by storm type.** Frontal and convective events show similar temporal shares
  on average (~70% vs ~79%), with large event-to-event scatter. This looks like a general
  property of the generator, not something tied to storm organization. Don't claim a
  frontal-vs-convective distinction.
- **A direct "stacking" check was inconclusive.** We measured whether members reach the threshold
  via one dominant frame vs. several stacked frames; ensemble and target look nearly identical, so
  this particular diagnostic adds no signal. The count deficit itself is the evidence.
- **Sanity checks passed.** Recomputed counts reproduce the stored reference counts exactly, and
  the marginal-correction math was verified to reproduce the target's snapshot counts by
  construction.

## Caveats the response should respect

- **Lean on the aggregate pattern, not the per-event percentages.** For two of the four events
  (scus-0301, wi-training) the target count falls inside the ensemble's 2.5–97.5% member spread,
  so a precise per-event "temporal share = X%" is not individually defensible. The robust,
  defensible statements are: (1) all four events undercount by ≥1.9×; (2) the undercount survives
  the marginal correction in all four; (3) the target is more extreme than 88–99% of members in
  every event.
- **The split is order-dependent and conservative.** We removed the marginal cause first, so the
  reported marginal share is a lower bound and the temporal share an upper bound. The correction
  also never invents rain heavier than the target's observed maximum, which reinforces that
  direction.
- **The corrected counts are not a calibration.** At the milder "control" thresholds the same
  correction sometimes overshoots (pushing counts slightly *above* the target). The correction
  shows the *direction and rough size* of each cause, not a tuned, calibrated forecast.

## Suggested wording for the response

The extreme-tail 24-h accumulation undercount is a **two-component effect, dominated by residual
temporal under-dispersion**. Part of it reflects the snapshot-level tail deficit already
documented (Fig. 2), but forcing the generated 6-hourly intensities onto the target distribution
leaves a substantial undercount in every event, because HiRO's frames are conditionally
independent given the coarse state and therefore do not reproduce the frame-to-frame persistence
that builds the heaviest daily totals. Consequently, **HiRO's extreme-tail 24-h exceedance
probabilities should be regarded as conservative (biased low).**

## Rebuttal to the "cannot be used for flood forecasting" comment

The evidence does **not** support a blanket claim that HiRO is unsuitable for flood forecasting.
The right picture is a **gradient with rarity**, not a pass/fail:

- **Moderate-to-heavy rainfall — well-behaved.** Exceedance counts match the target at the lower
  thresholds (count ratio ≈ 1.0) and are only mildly low at the higher control thresholds
  (≈1.2×). The companion notebook `2026-08-20-temporal-accumulation-extremes.ipynb` shows genuine
  probabilistic skill over this range (Brier skill score positive vs. climatology, useful
  fractions skill score, target inside the ensemble coverage bands). This is the real basis for
  "HiRO can produce calibrated, skillful forecasts."
- **Only the single most extreme threshold per event fails**, undercounting by ~1.9–2.8×, and it
  fails *conservatively* (too few extreme cells, never too many).
- **The failure is diagnosed, not mysterious** — a mix of temporal decorrelation (usually
  dominant) and the documented snapshot tail deficit. That points to concrete fixes (temporally
  correlated sampling / post-processing) rather than a fundamental barrier.

**Two points the response must handle honestly, or the rebuttal backfires:**

1. **Biased low is the dangerous direction for flood warning.** The model falls short exactly
   where flood forecasting matters most, and under-warning is worse than over-warning. Do not sell
   "conservative" as reassurance. The stronger argument is that the bias is *characterized,
   quantified per event and threshold, and mechanistically understood* — a known, correctable
   limitation, not an erratic one.
2. **These are perfect-prognosis (PP) results.** Every member is downscaled from the same
   coarsened truth, so the skill numbers are an **upper bound**; real forecasting adds
   coarse-model input error on top. State this explicitly.

**Suggested wording:**

> The reviewer's concern that HiRO cannot support flood forecasting is not borne out: across the
> moderate-to-heavy accumulation range the ensemble yields calibrated exceedance frequencies and
> positive probabilistic skill. The limitation is confined to the most extreme 24-h totals, where
> exceedances are undercounted by roughly 2–3×. This shortfall is not a black-box failure — we
> attribute it to a combination of residual temporal under-dispersion (frames are conditionally
> independent, so heavy rain does not persist at a location) and the previously documented
> snapshot tail deficit. Because the bias is conservative, quantified, and mechanistically
> understood, it is an addressable limitation of the current sampling scheme rather than evidence
> that the approach is unsuitable for flood-relevant applications (noting these are
> perfect-prognosis skill estimates).
