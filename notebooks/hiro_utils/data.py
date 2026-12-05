"""Data loading utilities and unit conversions for HiRO analysis."""

import xarray as xr

# Unit conversion constants
KG_TO_MM_PER_DAY = 86400  # Convert precipitation from kg/m2/s to mm/day


# GCS paths for X-SHiELD datasets
XSHIELD_GCS = (
    "gs://vcm-ml-raw-flexible-retention/2025-08-12-X-SHiELD-AMIP-downscaling/"
    "regridded-zarrs/gaussian_grid_180_by_360_refined_to_5760_by_11520/control/fluxes_2d.zarr/"
)
COARSENED_XSHIELD_GCS = (
    "gs://vcm-ml-raw-flexible-retention/2025-07-25-X-SHiELD-AMIP-FME/"
    "regridded-zarrs/gaussian_grid_180_by_360/control/fluxes_2d.zarr/"
)

def fix_variable_units_name(ds: xr.Dataset, var_name: str) -> xr.Dataset:
    """
    Convert precipitation variable from kg/m2/s to mm/day and update metadata.

    Args:
        ds: xarray Dataset containing the precipitation variable
        var_name: Name of the precipitation variable to convert

    Returns:
        The dataset with converted units (modifies in place and returns)
    """
    kg_to_mm_per_day = 86400  # (kg/m2/s) to (mm/day)
    ds[var_name].attrs['long_name'] = 'Surface Precipitation Rate'
    ds[var_name].attrs['units'] = 'mm/day'
    ds = ds.copy()
    ds[var_name] *= kg_to_mm_per_day  # convert from kg/m2/s to mm/day
    return ds

def select_event(ds, time, lats=None, lons=None):
    """Helper function to select event from dataset."""
    event_ds = ds.sel(time=time)
    if lats is not None:
        event_ds = event_ds.sel(latitude=lats, method="nearest")
    if lons is not None:
        event_ds = event_ds.sel(longitude=lons, method="nearest")
    return event_ds.squeeze()

def select_event_from_3km(time, path=XSHIELD_GCS, field="PRATEsfc", sel_lats=None, sel_lons=None):
    ds_3km = xr.open_zarr(path, consolidated=True)
    ds_3km = ds_3km.rename({"grid_xt": "longitude", "grid_yt": "latitude"})
    ds_3km = fix_variable_units_name(ds_3km, "PRATEsfc")[field]

    ds_3km = select_event(ds_3km, time, lats=sel_lats, lons=sel_lons)

    return ds_3km.load()

def select_event_from_coarse(
    time, path=COARSENED_XSHIELD_GCS, field="PRATEsfc", sel_lats=None, sel_lons=None
):
    ds_coarse = xr.open_zarr(path, consolidated=True)
    ds_coarse = ds_coarse.rename({"grid_xt": "longitude", "grid_yt": "latitude"})
    ds_coarse = fix_variable_units_name(ds_coarse, "PRATEsfc")[field]

    ds_coarse = select_event(ds_coarse, time, lats=sel_lats, lons=sel_lons)

    return ds_coarse.load()

    

