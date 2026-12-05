"""
HiRO Utilities - Shared helper module for ACE2-HiRO manuscript notebooks.

This module provides common utilities for:
- Data loading and unit conversions
- Spatial operations (upsampling, interpolation)
- Plotting with Cartopy
- Precipitation colormaps
"""

# Data loading and unit conversions
from hiro_utils.data import (
    KG_TO_MM_PER_DAY,
    XSHIELD_GCS,
    COARSENED_XSHIELD_GCS,
    fix_variable_units_name,
    select_event_from_3km,
    select_event_from_coarse,
    select_event,
)

# Spatial operations
from hiro_utils.spatial import (
    upsample_array,
    upsample_da,
    interpolate_torch,
    interpolate_da,
)

# Plotting utilities
from hiro_utils.plotting import (
    plot_cartopy_panel,
)

# Colormaps
from hiro_utils.colormaps import (
    make_precip_cmap,
)


__all__ = [
    # Data
    "KG_TO_MM_PER_DAY",
    "XSHIELD_GCS",
    "COARSENED_XSHIELD_GCS",
    "fix_variable_units_name",
    "select_event_from_3km",
    "select_event_from_coarse",
    "select_event",
    # Spatial
    "upsample_array",
    "upsample_da",
    "interpolate_torch",
    "interpolate_da",
    # Plotting
    "plot_cartopy_panel",
    # Colormaps
    "make_precip_cmap",
]