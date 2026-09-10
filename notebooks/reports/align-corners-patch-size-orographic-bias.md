# Hypothesis: `align_corners=True` interpolation as a cause of patch-size-dependent orographic bias

_Generated: 2026-08-30 (analysis only — no notebook run; numbers below are from a standalone torch check)_

**For:** andrep, to test later.
**Status:** hypothesis, mechanism demonstrated in isolation, **not yet confirmed on the model.**
**Relevant code:** `full-model/fme/downscaling/metrics_and_maths.py:255` (`interpolate`), called once
per forward pass at `full-model/fme/downscaling/models.py:313`
(`interpolate(normalized, self.downscale_factor)`), `downscale_factor = 32`.

## The observation this tries to explain

The downscaling model is trained on **16×16 coarse patches** (→ 512×512 fine, the event-ensemble
size). When we generate a grid **larger than the training patch size**, we see biases **particularly
tied to orography**.

## The candidate mechanism

The model's input first-guess is a bicubic upsample of the coarse fields, using exactly:

```python
def interpolate(tensor, scale_factor):        # metrics_and_maths.py
    return torch.nn.functional.interpolate(
        tensor, scale_factor=[scale_factor, scale_factor],
        mode="bicubic", align_corners=True,
    )
```

`torch.nn.functional.interpolate(..., scale_factor=S, align_corners=True)` produces a sampling grid
whose registration **depends on the input size N**. The source coordinate that output pixel *j*
reads from is

```
u(j) = j · (N − 1) / (N·S − 1)
```

so the effective spacing is `(N−1)/(N·S−1)` — a function of N — and the corners anchor at the
**whole input's** edges. The per-cell registration error then accumulates linearly with distance
from that anchor. A model trained at N=16 and run at N>16 therefore samples the coarse field from a
**systematically shifted** location, and the shift grows across the domain.

`align_corners=False` does **not** have this property: its scale_factor mapping is
`u(j) = (j+0.5)/S − 0.5`, independent of N — so a 16-wide patch and a 130-wide grid sample the
interior identically. (This is a documented PyTorch footgun with `align_corners=True` + `scale_factor`.)

## Evidence (standalone torch check, S=32)

Upsampling an identity coordinate ramp of length N by 32× and reading back the source coordinate each
fine cell samples. "Shift" = difference in sampled location between an N=16 input and an N=130 input,
at the **same physical location**, expressed in fine cells:

| coarse-cells from anchor corner | `align_corners=True` shift | `align_corners=False` shift |
|---:|---:|---:|
| 1  | **+2.5 fine cells**  | +0.0 |
| 5  | **+9.3 fine cells**  | +0.0 |
| 15 | **+23 fine cells**   | +0.0 (interior invariant) |

Interior effective spacing under `align_corners=True`: **0.02763** at N=16 vs **0.02909** at N=130
(block-true = 1/32 = 0.03125). Under `align_corners=False` the matched-interior shift is 0.0 (the
only difference at k=15 is a boundary artifact, because k=15 is the *edge* of the N=16 grid).

Reproducer:

```python
import numpy as np, torch, torch.nn.functional as F
S = 32
def sample_coords(N, ac):
    ramp = torch.arange(N, dtype=torch.float64).reshape(1, 1, 1, N)
    return F.interpolate(ramp, scale_factor=[S, S], mode="bicubic", align_corners=ac)[0, 0, 0].numpy()
for ac in (True, False):
    c16, c130 = sample_coords(16, ac), sample_coords(130, ac)
    for k in (1, 5, 15):
        print(ac, k, (c130[k*S] - c16[k*S]) * S)   # shift in fine cells
```

## Why this would surface as *orographic* bias specifically

1. **Fine topography is the fixed reference.** With `use_fine_topography=True` the model
   concatenates the *true* fine-grid orography (never interpolated) with the interpolated coarse
   fields. Training fixed the spatial relationship — "this coarse precip feature sits over that
   mountain" — at the 16×16 registration. On a larger grid the interpolated coarse fields slide by
   up to ~20+ fine cells relative to the fixed topography channel, so learned orographic enhancement
   lands in the wrong place.
2. **Orography has the sharpest gradients and the tightest coarse↔fine coupling.** Smooth
   large-scale precip tolerates a few-cell shift; orographic gradients do not — they are the first
   thing a registration drift corrupts.
3. **The drift grows with distance from the anchor corner** → near-zero on a true 16×16 patch,
   worsening as the domain expands. This matches "whenever we generate a grid larger than the patch,"
   and predicts the bias grows toward the far corner from input index (0,0).

## Tests to confirm (or rule out) — for later

The other obvious patch-size suspect is **windowed attention / positional encodings tied to 16**, so
the tests below are designed to isolate the interpolation from those.

1. **Tiled vs. whole-grid, same region.** Run inference tiled at exactly 16×16 (training
   registration) and again on the full grid over the same area. If the orographic bias appears
   **only** in the whole-grid case, it's a size-dependence and `interpolate` is the leading candidate.
2. **Bias-vs-position map.** Map the bias and check whether it grows with distance from the (0,0)
   corner. A **corner-anchored gradient** is the fingerprint of `align_corners=True` drift; a
   **per-window-periodic** pattern instead points at attention windows.
3. **A/B the op.** Swap `align_corners=False` (size-invariant) in a forward pass on the large grid.
   If the orographic bias collapses, confirmed. NB: a real fix needs **retraining/finetuning** with
   `align_corners=False` — the weights encode the current registration, so flipping it at inference
   alone will make things worse, not better.
4. **Confirm the call site sees the big tensor.** This only bites if the "larger grid" path actually
   feeds N>16 into `interpolate(normalized, downscale_factor)`. If generation already tiles the
   interpolate step to 16, the interpolation is not the culprit — check first.

## Caveats

- Hypothesis consistent with the evidence and the mechanism is demonstrated in isolation, **not
  proven for this model.** Rule out windowed-attention / positional-encoding size coupling via test 2.
- The precise `align_corners=True` source-index formula can vary slightly with PyTorch's
  `recompute_scale_factor` handling across versions; the qualitative result (size-dependent
  registration that drifts with distance from the anchor) is robust and is what matters here.
- Fixes ranked: (a) **tile inference to the exact training patch** (16×16, overlap-and-blend to hide
  seams) — no retraining, immediate; (b) **finetune/retrain with `align_corners=False`** — removes
  the size-dependence permanently; (c) train on **variable patch sizes** so the model is robust to
  the registration.
