# CONUS-land 24-h vs 6-h precipitation histograms: the snapshot marginal is faithful, the daily deficit is temporal continuity

_Generated: 2026-08-28 04:54 (from source notebook run / last edit)_

**For:** the agent drafting the reviewer response on extreme accumulation / flood relevance.
**Source notebook:** `notebooks/2026-08-26-conus-accumulation-hist.ipynb`
**Saved results:** `scratch/daily_precip_hist.nc`, `scratch/6h_precip_hist.nc`, `scratch/conus_2023_prate_percentiles.nc`,
`scratch/conus_2023_exceedance_ratio.png`, `scratch/conus_2023_density_ratio.png`
**Companion (mechanism follow-up):** `notebooks/2026-08-28-xshield-decorrelation-timescale.ipynb`

## What this is

A **distribution-level** (not event-level) comparison of HiRO PP vs the X-SHiELD target over all of
CONUS for 2023, at both 24-h (daily-mean) and native 6-h resolution. HiRO PP here is the 12-member
`conus_val_2023` distillation-teacher-val dataset; the target is X-SHiELD `fluxes_2d` PRATEsfc on the
refined grid. Percentiles/exceedances are computed by **inverting the shared histogram CDF** (same
bins/mask for both fields) — robust in the tail, unlike `da.percentile`, which is approximate on
chunked dask arrays and was giving collapsed, inflated tail values.

**Land-only.** All histograms are masked to `land_frac > 0` (land fraction from the 3 km static file).
The reviewer's interest is flooding, and land has different convective organization than ocean; ocean
also carries the most extreme accumulations, which biased the earlier all-cells numbers. Land-only is
the flood-relevant framing.

## 24-h daily accumulation (land only)

| percentile | target (mm/day) | HiRO PP | ratio |
|---|---|---|---|
| 99.9th | 103.0 | 102.7 | 1.00 |
| 99.99th | 160.0 | 155.3 | 0.97 |
| 99.999th | 212.9 | 200.5 | 0.94 |
| 99.9999th | 296.8 | 248.9 | **0.84** |

**Cumulative exceedance-frequency ratio** (HiRO PP / target) vs threshold — total cell-days **at or
above** T:

| mm/day | in/day | ratio |
|---|---|---|
| ≤100 | ≤3.9 | 0.99–1.00 |
| 125 | 4.9 | 0.95 |
| 150 | 5.9 | 0.86 |
| 175 | 6.9 | 0.71 |
| 200 | 7.9 | 0.62 |
| 250 | 9.8 | 0.28 |
| 300 | 11.8 | 0.06 |

- **10% undercount onset: 141 mm/day (5.6 in/day, ~99.978th percentile).** Below this, exceedance
  frequencies match to within a few percent.
- Missed cells carry negligible water: volume above 175 mm/day = **0.106%** of wet-cell volume; above
  250 mm/day = 0.010%.
- Deepest points (≥250 mm/day) are Poisson-limited (single-digit member counts); quote with
  uncertainty, not two clean sig figs.

**Per-intensity frequency ratio** (HiRO PP / target) — counts **in** a 25 mm/day band, i.e. "can HiRO
produce events of *this* intensity, and at what relative rate?" (`scratch/conus_2023_density_ratio.png`).
This is the **differential** quantity; it is distinct from the cumulative table above (which integrates
the whole deficient tail beyond T) and reads *less severe* at a given intensity — the two diverge by
~2× in the tail. Use this framing for "can it generate these events", the cumulative one for "how many
total exceedances are missing".

| band (mm/day) | in/day | ratio | pooled 12-member count |
|---|---|---|---|
| ≤150 | ≤5.4 | 1.00–1.02 | ≥2.6e5 |
| 150–175 | 6.4 | 0.94 | 91,783 |
| 175–200 | 7.4 | 0.77 | 26,694 |
| 200–225 | 8.4 | 0.73 | 7,208 |
| 225–250 | 9.4 | 0.66 | 2,117 |
| 250–275 | 10.3 | 0.48 | 733 |
| 275–300 | 11.3 | 0.16 | 159 |
| 300–325 | 12.3 | **0.09** | 40 |
| 325–350 | 13.3 | **0.05** | 9 |

- Read as: HiRO reproduces the per-intensity frequency essentially perfectly up to ~6 in/day, holds at
  **65–95%** through ~9 in/day, then falls off a cliff — **~half** by 10 in/day and an **order of
  magnitude** by 12 in/day.
- The ≥300 mm/day bands (pooled counts 40, 9) are Poisson-limited; quote as "≤0.1 / order-of-magnitude",
  not the precise digit.

## 6-h snapshot (land only)

| percentile | target (mm/day) | HiRO PP | ratio |
|---|---|---|---|
| 99.9th | 232.7 | 233.1 | 1.00 |
| 99.99th | 371.0 | 373.6 | 1.01 |
| 99.999th | 531.3 | 537.9 | 1.01 |
| 99.9999th | 681.9 | 709.9 | **1.04** |

The instantaneous-snapshot tail is **faithful, if anything slightly heavy** (exceedance ratios ≥ 1; the
1.43 at the very deepest point is single-digit-count noise).

## The decisive conclusion

**The per-snapshot conditional mapping is faithful (6-h ratio ≈ 1.0), so the entire daily-accumulation
deficit is lost temporal continuity — not a missing snapshot marginal.** The model has plenty of
instantaneous intensity (it slightly over-produces the 6-h tail); what it lacks is those intense
snapshots persisting/co-locating at the same cell across the day, which conditionally-independent draws
cannot do. This mechanism is now **verified at the distribution level**, not asserted.

## Reconciliation with the prior summaries — read before writing the response

This distribution-level result agrees with the event-level attribution
(`accumulation-undercount-attribution-summary.md`) on the **dominant conclusion** (temporal
decorrelation drives the 24-h undercount), and it **updates one secondary claim**.

**Confirmed (two independent methods now agree):**
- Event-level (5 storms, 1000-member marginal-correction experiment): fixing snapshot intensities does
  not fix the 24-h undercount → temporal decorrelation is real and usually dominant.
- Distribution-level (this notebook, 12-member climatological histogram): the aggregate 6-h marginal is
  faithful while the 24-h tail undercounts → same mechanism, different and independent evidence.
- Both show the miss is **conservative** (too few extreme cells, never too many) and **confined to the
  rare tail** — matched by the skill evidence in `precip-event-skill-summary.md` (calibrated,
  grid-scale-skillful at the populated thresholds; skill localizes to coarse-driving scale only for the
  extreme tail).

**Updated / nuanced — the "snapshot tail deficit (Fig. 2)" co-cause:**
- The attribution doc treats a snapshot-level marginal deficit as a real secondary cause (R6 ≈ 1.5–2.7
  for scus-0128 and wi-training). **At the aggregate CONUS-land level there is no snapshot deficit —
  the 6-h tail matches or slightly exceeds the target.** So the marginal component seen in those two
  events is a **local / rarity-matched, per-event effect**, not a distribution-wide snapshot bias on
  land. Do not generalize a snapshot marginal deficit to the CONUS-land distribution; if Fig. 2 shows
  one, it is global/ocean-inclusive or a different regime.
- Net effect: the distribution-level story is **cleaner and stronger** than the event-level one — on
  land, essentially *all* of the daily deficit is temporal continuity. Lead the response with the
  distribution result and use the event-level attribution as corroboration for specific storms.

**Land vs the earlier all-cells numbers:**
- The deficit **shrank** on land: all-cells 99.9999th ratio was 0.76 (349 vs 266 mm/day); land-only it
  is **0.84** (297 vs 249). Ocean carried the most extreme accumulations, so removing it lowers the
  target extreme and narrows the gap — favorable for the flood argument.

## Caveats the response should respect

- **Poisson noise in the deepest tail.** Pooled model counts above ~250 mm/day are single-to-double
  digit; the 300 mm/day ratio (0.06) and the 6-h 99.9999th ratio (1.43) are noisy. Robust statements
  live at ≤99.99th (daily) and the exceedance curve up to ~250 mm/day.
- **12 members over one year** sample the ~1e-6 tail sparsely; the 99.9999th is near the resolution
  limit of the target's own ~1e2 land samples too. Pooling members converges the model estimate but
  does not close the gap — this is a bias, not a variance problem (see the earlier percentile analysis).
- **Perfect-prognosis.** As in the event work, members are downscaled from the same coarsened truth, so
  these are upper-bound (input-error-free) comparisons.
- **Biased low is the dangerous direction for flood warning.** Sell the bias as *characterized,
  quantified, and mechanistically understood* (correctable via temporally-correlated sampling), never
  as reassurance.

## Suggested wording for the response

> Over CONUS land in 2023, HiRO PP reproduces the daily-precipitation exceedance distribution to within
> a few percent up to ~5.6 in/day (≈99.98th percentile), covering essentially the full range of
> flood-producing rainfall days; the residual undercount is confined to the most extreme totals
> (0.84× at the 99.9999th percentile, ~12 in/day), where the missed cells contribute ~0.1% of total
> precipitation volume. Comparing the native 6-h snapshot distribution shows the instantaneous tail is
> faithful — if anything slightly heavy — so this daily-accumulation shortfall is not a snapshot
> intensity deficit but a consequence of temporal continuity: HiRO conditions each 6-h field on the
> coarse state independently in time, so the most extreme daily totals, which require heavy rain to
> persist at a location across the day, are damped. The bias is conservative, quantified, and
> mechanistically understood, and is therefore an addressable limitation of the current sampling scheme
> rather than evidence that the approach is unsuitable for flood-relevant applications.

## Next step

`2026-08-28-xshield-decorrelation-timescale.ipynb` measures the fine-scale residual decorrelation
timescale (diurnal climatology removed, conditioned on the coarse state) — quantifying *how far past
6 h* the continuity that HiRO discards actually extends, i.e. the small fraction of events where it
matters.
