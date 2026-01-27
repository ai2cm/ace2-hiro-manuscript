"""Plotting utilities for Cartopy maps and figure formatting."""

from typing import Optional, Tuple

import cartopy.crs as ccrs
import cartopy.feature as cfeature
import matplotlib.pyplot as plt
import numpy as np


def plot_cartopy_panel(
    da, ax, title, left_labels=True, 
    bottom_labels=True, lower_threshold=None, y_val=1.05, 
    **plot_kwargs
):
    """
    Plot a DataArray on a Cartopy map with coastlines and gridlines.

    Args:
        da: xarray DataArray to plot
        ax: Matplotlib axes with Cartopy projection
        title: Title for the subplot
        left_labels: Show latitude labels on left
        bottom_labels: Show longitude labels on bottom
        lower_threshold: Minimum value to display (values below set to NaN)
        y_val: Vertical position of title
        **plot_kwargs: Additional arguments passed to data.plot()

    Returns:
        The plot result from da.plot()
    """
    if lower_threshold is not None:
        da = da.where(da >= lower_threshold)

    res = da.plot(
        ax=ax,
        **plot_kwargs
    )

    ax.coastlines(lw=0.5, zorder=0)
    ax.add_feature(cfeature.COASTLINE, linewidth=0.5)
    ax.add_feature(cfeature.LAND, alpha=0.6)
    ax.add_feature(cfeature.OCEAN, alpha=0.6)
    ax.set_title(title, va="center", y=y_val, pad=10)

    gl = ax.gridlines(
        draw_labels=True, dms=True, x_inline=False, y_inline=False, alpha=0.3
    )
    gl.top_labels = False
    gl.right_labels = False
    if not left_labels:
        gl.left_labels = False
    if not bottom_labels:
        gl.bottom_labels = False

    return res
