# HiRO-ACE manuscript: analysis and figures

Analysis and plotting code for the HiRO-ACE paper ([arXiv:2512.18224](https://arxiv.org/abs/2512.18224)).
HiRO-ACE pairs ACE2S, a stochastic 100 km atmosphere emulator, with HiRO, a diffusion model that downscales
its output to 3 km precipitation. Each notebook in `notebooks/` makes one or more of the paper's figures from
small, pre-computed data files, so the figures can be remade without the original model runs.

## Where everything is

| What | Where |
|---|---|
| Model code (training and inference) | [`ai2cm/ace` v2026.10.0](https://github.com/ai2cm/ace/tree/v2026.10.0) |
| Model checkpoints, training and inference configs | HuggingFace [`allenai/HiRO-ACE`](https://huggingface.co/allenai/HiRO-ACE) |
| X-SHiELD training data, 3 km HiRO-ACE outputs | HuggingFace bucket [`allenai/ai2cm-xshield`](https://huggingface.co/buckets/allenai/ai2cm-xshield) |
| Figure data plus a copy of this repository | Zenodo [10.5281/zenodo.18475757](https://doi.org/10.5281/zenodo.18475757) |

## Remaking the figures

1. Create a Python environment with `fme` (`pip install fme==2026.10.0`, which brings in xarray, dask and
   torch), plus `matplotlib`, `cartopy`, `scipy` and `pandas`.
2. Download the figure data from [Zenodo](https://doi.org/10.5281/zenodo.18475757) and put its
   `zenodo_intermediates/` folder at `notebooks/zenodo_intermediates/`. The data is about 1.2 GB and is not
   stored in git.
3. Run a figure notebook from inside `notebooks/`. Figures are written to `notebooks/pngs/`.

`notebooks/zenodo_intermediates/MANIFEST.md` lists which notebook and data files make each figure and table,
and the known limitations.

## Contents

- **`notebooks/*.ipynb`:** one notebook per figure or group of figures (see the MANIFEST for the mapping).
  - `schematic-panels-*.ipynb` draw the Fig 1 panels. They read raw model output that is not archived, so
    they cannot be rerun from the Zenodo data.
  - `store-intermediate-for-zenodo.ipynb` made the figure data from the full model outputs. It needs access
    to our internal storage and is included to show how the data was made, not to be run.
- **`notebooks/hiro_utils/`:** shared helpers for the notebooks (data loading, regridding, plotting, colormaps).
- **`notebooks/pngs/`:** the rendered figures.
- **`scripts/`:** job-submission scripts for some of the event ensembles (ACE2S runs around the Washington
  atmospheric river, and HiRO downscaling of 6-hourly ACE2S event outputs). They use our internal cluster
  and storage, so they are for reference only. The published configs in `allenai/HiRO-ACE` are the way to
  rerun the models.

## Citation

If you use this code or data, please cite the paper and the Zenodo record:

- HiRO-ACE paper: https://arxiv.org/abs/2512.18224
- Analysis code and figure data: https://doi.org/10.5281/zenodo.18475757

## License

Apache 2.0; see `LICENSE`.
