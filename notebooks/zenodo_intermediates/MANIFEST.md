# Figure data for the HiRO-ACE manuscript

This folder holds the processed data behind the manuscript's figures and tables. Each figure notebook in
`notebooks/` reads its data from here, so every data-based figure can be remade without access to the
original model runs (about 1.2 GB in total). Fig 1 is the one exception; see "Not included" below.

## How to use

1. Install the Python environment used for the notebooks (`fme` conda env: xarray, matplotlib, cartopy).
2. Put this folder at `notebooks/zenodo_intermediates/`.
3. Run the figure notebook listed below from inside `notebooks/`. Figures are written to `notebooks/pngs/`. The spread-skill PDFs go to `notebooks/`, and Table S2 is printed.

`notebooks/store-intermediate-for-zenodo.ipynb` is the script that created most of these files from the
full model outputs. It needs access to those outputs and is included for transparency, not to be run.

Tip: the 3 km fields are float32. Convert to float64 before taking means or RMS
(`.astype("float64")`), otherwise `xarray` with `bottleneck` 1.6 can lose precision.

## Abbreviations

- **X-SHiELD:** the 3 km global storm-resolving simulation used as the reference ("target").
- **ACE2S:** the stochastic coarse (100 km) emulator. **ACE2:** the deterministic baseline.
- **HiRO-ACE:** HiRO downscaling of ACE2S output to 3 km.
- **HiRO-PP:** HiRO "perfect prediction", downscaling coarsened X-SHiELD instead of ACE2S output.

## Files by figure

| Figure / table | Notebook | Files | What they contain |
|---|---|---|---|
| Fig 2 | `global-histogram-and-power-spectrum-2023` | `global/global_histograms_2023_updated.npz`, `global/global_zonal_power_spectra_2023_updated.npz` | 2023 global precipitation histograms and zonal power spectra for X-SHiELD, HiRO-ACE, HiRO-PP and bicubic-interpolated coarse input |
| Fig 3 | `west-coast-highlight-time-mean` | `west_coast_highlight/*.nc` (5 files) | 2023 US West Coast mean precipitation: coarse and fine X-SHiELD, ACE2S, HiRO-ACE (ACE2S member ic0001), HiRO-PP |
| Fig 4 | `wpac-cyclone-hiro-ace-ensemble` | `events/wpac_cyclone/` | Western Pacific cyclone landfall, 2023-05-10: X-SHiELD target, coarse inputs, 128-member HiRO-ACE ensemble |
| Fig 5, S5 | `ace-x-shield-comparisons` | `power_spectrum_histogram/fig5_spectra_histograms.json`, `rmse_matrix/aces_time_mean_rmse.json` | Precipitation spectra and histograms; time-mean RMSE of 12 variables for ACE2, ACE2S and an X-SHiELD-only ACE |
| Fig 6 | `ace2s-coarse-precip-bias-noise-floor` | `noise_floor/ace2s_coarse_bias_noisefloor.nc` | ACE2S 10-year coarse precipitation bias, and the X-SHiELD interannual noise floor used for significance hatching |
| Fig 7 | `wa-ar-hiro-pp` | `events/wa_ar/` | Washington atmospheric river, 2023-02-06: X-SHiELD target, coarse input, 128-member HiRO-PP ensemble |
| Fig 8, S9 | `phl-cyclone-landfall-hiro-pp-ensemble-and-histogram` | `events/phl_cyclone/` | Philippines cyclone landfall, 2023-10-27: X-SHiELD target, coarse input, 128-member HiRO-PP ensemble |
| Fig 9, S10 | `west-coast-time-mean-and-noise-floor-hiro-pp` | `west_coast/west_coast_time_mean_16ens.nc`, `global/global_time_means_2023.nc` | 16-member HiRO-PP 2023 mean over the US West Coast (mm/day), compared with X-SHiELD |
| Fig 10, S11 | `conus-accumulation-6h-vs-24h-histograms` | `conus_accumulation/*.nc` | 6-hour and 24-hour precipitation histograms and tail percentiles over CONUS, 2023 (12 HiRO-PP members, plus HiRO-ACE) |
| Fig 11 | `hiro-ace-pnw-10yr` | `pnw/*.nc`, `noise_floor/ace2s_coarse_bias_noisefloor.nc` | Pacific Northwest 2014–2023 mean precipitation from HiRO-ACE (one ACE2S member, ic0001) and X-SHiELD, plus coarse bias |
| Fig 12, S12 | `global-time-mean-2023` | `global/global_time_means_2023.nc` | 2023 mean precipitation at 3 km: X-SHiELD (`target`), HiRO-ACE (`combined`), HiRO-PP (`perfect`); the HiRO fields cover 65°S–65°N |
| S1, S2, S6, S7 | `ace2s-tropical-cyclones` | `tropical_cyclones/*tracks.txt` | Tropical cyclone tracks (TempestExtremes 2.4.2) from 10-year ACE2S and ACE2 runs and 11 years of 1° X-SHiELD |
| S8 | `era5-ace2s-xshield-bias-maps` | `era5_ace2s/era5_ace2s_2014_2023_time_mean.nc` | 2014–2023 mean precipitation for ERA5, ACE2S and X-SHiELD at 1° |
| S13 | `orographic-histograms-gt2km` | `orographic/*.nc` | Precipitation histograms over terrain higher than 2 km, globally and for 4 mountain regions |
| Table S1, Text S5 | `spread-skill-ratio-ssr` | `spread_skill/*.nc` | Spread-skill ratio curves for the CONUS and Maritime Continent HiRO-PP ensembles |
| Table S2 | `hiro-ace-ace2s-bias-decomposition` | `global/global_time_means_2023.nc`, `global/ace2s_coarse_timemean_2023.nc` | 2023 means used to split HiRO-ACE bias into a coarse (ACE2S) part and a downscaling part |

The two largest files are `global/global_time_means_2023.nc` (760 MB) and `west_coast/west_coast_time_mean_16ens.nc`
(92 MB). They are reductions of very large 3 km outputs and would take hours to recompute.

## Not included

- **Fig 1:** the schematic panels are drawn from raw model frames that are not archived here.
- **S3, S4:** hand-drawn diagrams with no underlying data.
- **Full model outputs:** the 3 km global 2023 HiRO-ACE and HiRO-PP fields, the ACE2S input and X-SHiELD
  are published separately on HuggingFace (`allenai/ai2cm-xshield`). The model checkpoints and run
  configurations are in `allenai/HiRO-ACE`.

## Known limitations

- **Fig 2 spectra:** the X-SHiELD, HiRO-ACE and HiRO-PP spectra were carried over from an earlier processing
  pass. Only the coarse-input spectrum was recomputed in the final pipeline.
- **Fig 11:** HiRO-ACE is a single 10-year ensemble member (ic0001), not an ensemble mean.
