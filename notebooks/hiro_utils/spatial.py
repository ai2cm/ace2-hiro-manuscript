"""Spatial operations for upsampling, interpolation, and region subsetting."""

from typing import Tuple

import numpy as np
import xarray as xr
import torch


def upsample_array(x: np.ndarray, scale_factor: int) -> np.ndarray:
    """
    Upsample a 2D NumPy array by a factor using repeating (no interpolation).

    Args:
        x: Input array of shape (n, m)
        scale_factor: Factor by which to upsample each dimension

    Returns:
        Upsampled array of shape (n*scale_factor, m*scale_factor)
    """
    x = np.repeat(x, scale_factor, axis=0)
    x = np.repeat(x, scale_factor, axis=1)
    return x


def upsample_da(da: xr.DataArray, scale_factor: int, template: xr.DataArray = None) -> xr.DataArray:
    """
    Upsample an xarray DataArray by a factor using repeating (no interpolation).

    Args:
        da: Input DataArray with 'latitude' and 'longitude' dimensions
        scale_factor: Factor by which to upsample each spatial dimension
        template: Optional DataArray to copy coordinates from
    """
    upsampled_arr = upsample_array(da.values, scale_factor)

    new_da = xr.DataArray(
        upsampled_arr,
        coords=template.coords if template is not None else None,
        dims=template.dims if template is not None else None,
        attrs=da.attrs,
        name=da.name
    )
    return new_da


def interpolate_torch(tensor, scale_factor: int):
    """
    Bicubic interpolation of a tensor using PyTorch.

    Args:
        tensor: PyTorch tensor of shape (N, C, H, W) or (C, H, W) or (H, W)
        scale_factor: Factor by which to upsample spatially

    Returns:
        Interpolated tensor with spatial dimensions scaled by scale_factor

    Note:
        Requires PyTorch to be installed. Import is done inside function
        to avoid requiring PyTorch for other utilities.
    """

    return torch.nn.functional.interpolate(
        tensor,
        scale_factor=[scale_factor, scale_factor],
        mode="bicubic",
        align_corners=True,
    )


def interpolate_da(
    da: xr.DataArray,
    scale_factor: int,
    template: xr.DataArray = None,
) -> xr.DataArray:
    """
    Bicubic interpolation of an xarray DataArray using PyTorch.

    Args:
        da: Input DataArray with 'latitude' and 'longitude' dimensions
        scale_factor: Factor by which to upsample spatially

    """
    arr = da.values
    if len(arr.shape) < 4:
        if len(arr.shape) < 2:
            raise ValueError("DataArray must have at least 2 spatial dimensions")
        unsqueeze_num = 4 - len(arr.shape)
        for _ in range(unsqueeze_num):
            arr = np.expand_dims(arr, axis=0)

    tensor = torch.from_numpy(arr)
    interpolated_tensor = interpolate_torch(tensor, scale_factor=scale_factor)
    interpolated_arr = interpolated_tensor.numpy().squeeze()

    new_da = xr.DataArray(
        interpolated_arr,
        coords=template.coords if template is not None else None,
        dims=template.dims if template is not None else None,
        attrs=da.attrs,
        name=da.name
    )
    return new_da