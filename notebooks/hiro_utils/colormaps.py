"""Precipitation colormaps and normalization utilities."""
import matplotlib.colors as colors
import matplotlib.pyplot as plt
import numpy as np


DEFAULT_PRECIP_CLEVS = [
    0,
    0.5,
    1,
    2.5,
    5,
    7.5,
    10,
    15,
    20,
    30,
    40,
    50,
    70,
    100,
    150,
    200,
    250,
    300,
    400,
    500,
    700,
    1000,
    1500,
]

def make_precip_cmap(max_value=None, clevs=DEFAULT_PRECIP_CLEVS, cmap_name="turbo"):

    if max_value is not None:
        # find index of first value in clevs greater than max_value
        idx = np.argmax(np.array(clevs) > max_value)
        if idx > 0:
            clevs = clevs[:idx]
        else:
            raise ValueError("max_value is less than the minimum clev value")
    

    clevs = clevs[1:]
    cmap = plt.get_cmap(cmap_name)

    # extract all colors from the turbo map
    step = max(1, cmap.N // len(clevs))
    cmaplist = [cmap(i) for i in range(cmap.N)]
    cmaplist = cmaplist[0::step][:len(clevs)]

    # create the new map
    cmap = colors.LinearSegmentedColormap.from_list(
        'Custom cmap', cmaplist, cmap.N)

    # define the bins and normalize
    bounds = clevs
    norm = colors.BoundaryNorm(bounds, cmap.N)

    return cmap, norm 
