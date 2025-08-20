# =============================================================================
# PREDICTING FLOOD DEPTH USING CONVOLUTIONAL NEURAL NETWORK
# =============================================================================

# IMPORT PYTHON LIBRARIES 
import gc
import math
import os
from typing import Dict, List, Optional, Tuple


import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import Affine
from sklearn.model_selection import train_test_split
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

# I. IMPORT RASTER DATA 
# I.I IMPORT PRECIPITATION DATA 
def precipitation_data(folder_path, as_array=True):
    """
    Load all raster files from a folder into a dictionary.
    Parameters
    ----------
    folder_path : str
        Path to the folder containing raster files.
    as_array : bool, optional (default=True)
        If True, return numpy arrays. If False, return rasterio dataset objects.
    Returns
    -------
    dict
        Dictionary with filenames as keys and raster data/objects as values.
    """
    # Define the folder path 
    folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Precipitation"
    # Define a dictionary
    precipitation_data = {}
    # Set a for loop function to import precitipation data within a folder
    for file in os.listdir(folder_path):
        if file.endswith((".tif", ".tiff")):
            filepath = os.path.join(folder_path, file)
            with rasterio.open(filepath) as src:
                if as_array:
                    precipitation_data[file] = src.read() 
                else:
                    precipitation_data[file] = rasterio.open(filepath)  
    # Return the function
    return precipitation_data
precipitation_data = precipitation_data()
# I.II IMPORT FLOOD DEPTH DATA
def flood_depth_data(as_array=True):
    """
    Load all flood depth raster files from a folder into a dictionary.
    Parameters
    ----------
    as_array : bool, optional (default=True)
        If True, return numpy arrays. If False, return rasterio dataset objects.
    Returns
    -------
    dict
        Dictionary with filenames as keys and raster data/objects as values.
    """
    # Define the folder path 
    folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Flood Depth"
    # Define a dictionary
    flood_depth_dict = {}
    # Import flood depth rasters from the folder
    for file in os.listdir(folder_path):
        if file.endswith((".tif", ".tiff")):
            filepath = os.path.join(folder_path, file)
            with rasterio.open(filepath) as src:
                if as_array:
                    flood_depth_dict[file] = src.read()  # numpy array
                else:
                    flood_depth_dict[file] = rasterio.open(filepath)  # rasterio object
    # Return the function
    return flood_depth_dict
flood_depth_data = flood_depth_data()
# I.III IMPORT TOPOGRAPHY DATA
def topography_data(as_array=True):
    """
    Load all topography raster files from a folder into a dictionary.
    Parameters
    ----------
    as_array : bool, optional (default=True)
        If True, return numpy arrays. If False, return rasterio dataset objects.
    Returns
    -------
    dict
        Dictionary with filenames as keys and raster data/objects as values.
    """
    # Define the folder path 
    folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Topography"
    # Define a dictionary
    topo_dict = {}
    # Import topography rasters from the folder
    for file in os.listdir(folder_path):
        if file.endswith((".tif", ".tiff")):
            filepath = os.path.join(folder_path, file)
            with rasterio.open(filepath) as src:
                if as_array:
                    topo_dict[file] = src.read()  # numpy array
                else:
                    topo_dict[file] = rasterio.open(filepath)  # rasterio object
    # Return the function
    return topo_dict
topography_data = topography_data()
# I.IV IMPORT LAND SUBSIDENCE DATA
def land_subsidence_data(as_array=True):
    """
    Load all land subsidence raster files from a folder into a dictionary.
    Parameters
    ----------
    as_array : bool, optional (default=True)
        If True, return numpy arrays. If False, return rasterio dataset objects.
    Returns
    -------
    dict
        Dictionary with filenames as keys and raster data/objects as values.
    """
    # Define the folder path 
    folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Land Subsidence"
    # Define a dictionary
    land_subsidence_dict = {}
    # Import land subsidence rasters from the folder
    for file in os.listdir(folder_path):
        if file.endswith((".tif", ".tiff")):
            filepath = os.path.join(folder_path, file)
            with rasterio.open(filepath) as src:
                if as_array:
                    land_subsidence_dict[file] = src.read()  # numpy array
                else:
                    land_subsidence_dict[file] = rasterio.open(filepath)  # rasterio object
    # Return the function
    return land_subsidence_dict
land_subsidence_data = land_subsidence_data()
# I.V IMPORT LAND USE LAND COVER 
def land_use_cover_data(as_array=True):
    """
    Load all Land Use Land Cover (LULC) raster files from a folder into a dictionary.
    Parameters
    ----------
    as_array : bool, optional (default=True)
        If True, return numpy arrays. If False, return rasterio dataset objects.
    Returns
    -------
    dict
        Dictionary with filenames as keys and raster data/objects as values.
    """
    # Define the folder path 
    folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Land Use Land Cover"
    # Define a dictionary
    lulc_dict = {}
    # Import LULC rasters from the folder
    for file in os.listdir(folder_path):
        if file.endswith((".tif", ".tiff")):
            filepath = os.path.join(folder_path, file)
            with rasterio.open(filepath) as src:
                if as_array:
                    lulc_dict[file] = src.read()
                else:
                    lulc_dict[file] = rasterio.open(filepath)
    # Return the function
    return lulc_dict
# Example usage
land_use_cover_data = land_use_cover_data()

# II. NORMALIZE RASTER VALUE
def normalize_raster_dict(raster_dict):
    """
    Normalize all raster arrays in a dictionary to the range [0, 1].
    Parameters
    ----------
    raster_dict : dict
        Dictionary with filenames as keys and numpy arrays as values.
    Returns
    -------
    dict
        Dictionary with the same keys and normalized arrays as values.
    """
    # Define a dictionary
    normalized_dict = {}
    # Set a for loop function
    for key, arr in raster_dict.items():
        # Ensure array is numpy
        arr = np.array(arr, dtype=float)
        # Calculate min and max
        arr_min, arr_max = np.nanmin(arr), np.nanmax(arr)
        if arr_max > arr_min:  # avoid division by zero
            norm_arr = (arr - arr_min) / (arr_max - arr_min)
        else:
            norm_arr = np.zeros_like(arr)
        normalized_dict[key] = norm_arr
    # Return the function
    return normalized_dict
precipitation_data  = normalize_raster_dict(precipitation_data)
flood_depth_data    = normalize_raster_dict(flood_depth_data)
topography_data     = normalize_raster_dict(topography_data)
subsidence_data     = normalize_raster_dict(land_subsidence_data)
land_use_cover_data = normalize_raster_dict(land_use_cover_data)

# III. CHECK CORELATION AND MULTICORELATION BETWEEN FEATURES 
def raster_correlation(precipitation_data, flood_depth_data, 
                       topography_data, subsidence_data, land_use_cover_data,
                       method="pearson"):
    """
    Compute correlation and multi-correlation between raster features.
    Parameters
    ----------
    precipitation_data, flood_depth_data, topography_data, 
    subsidence_data, land_use_cover_data : dict
        Dictionaries containing raster numpy arrays (normalized recommended).
    method : str, optional (default="pearson")
        Correlation method: "pearson", "spearman", or "kendall".
    Returns
    -------
    pandas.DataFrame
        Correlation matrix between features.
    """
    # Flatten each dictionary (take first raster if multiple exist)
    def flatten_dict(raster_dict):
        first_key = list(raster_dict.keys())[0]
        return raster_dict[first_key].flatten()
    data = {
        "Precipitation": flatten_dict(precipitation_data),
        "Flood Depth": flatten_dict(flood_depth_data),
        "Topography": flatten_dict(topography_data),
        "Subsidence": flatten_dict(subsidence_data),
        "Land Use Cover": flatten_dict(land_use_cover_data),
    }
    # Build DataFrame
    df = pd.DataFrame(data)
    # Drop rows with NaNs
    df = df.dropna()
    # Compute correlation matrix
    corr_matrix = df.corr(method=method)
    # Return the function
    return corr_matrix
corr_matrix = raster_correlation(
    precipitation_data,
    flood_depth_data,
    topography_data,
    land_subsidence_data,
    land_use_cover_data,
    method="pearson"
)

# IV. DEFINE ARAY HANDLING
def _first_band(arr: np.ndarray) -> np.ndarray:
    """
    Ensure array is 2D (H, W).
    Accepts (B, H, W) or (H, W). If (B, H, W), take band 0.
    """
    arr = np.asarray(arr)
    if arr.ndim == 3:
        # assume (bands, H, W)
        return arr[0]
    elif arr.ndim == 2:
        return arr
    else:
        raise ValueError(f"Unexpected array shape {arr.shape}; expected (H,W) or (B,H,W).")
def _common_keys(dicts: List[Dict[str, np.ndarray]]) -> List[str]:
    """Return sorted list of keys present in all dictionaries."""
    key_sets = [set(d.keys()) for d in dicts]
    common = set.intersection(*key_sets)
    return sorted(common)
def _valid_mask(arrs: List[np.ndarray]) -> np.ndarray:
    """Valid where all arrays are finite (not NaN/inf)."""
    mask = np.ones_like(arrs[0], dtype=bool)
    for a in arrs:
        mask &= np.isfinite(a)
    return mask

# V. DATASET BUILDER
def build_patch_dataset(
    precipitation_data: Dict[str, np.ndarray],
    flood_depth_data: Dict[str, np.ndarray],
    topography_data: Dict[str, np.ndarray],
    land_subsidence_data: Dict[str, np.ndarray],
    land_use_cover_data: Dict[str, np.ndarray],
    patch_size: int = 64,
    samples_per_tile: int = 64,
    batch_size: int = 8,
    shuffle: bool = True,
    seed: Optional[int] = 42,
):
    """
    Create a tf.data.Dataset yielding (X, y) batches.
    X: (patch_size, patch_size, C) where C = 4 feature channels
    y: (patch_size, patch_size, 1) flood depth target

    Assumptions:
      - Each dict has rasters with the same shape for the same filename key.
      - Arrays are reasonably aligned (same grid/resolution/extent).
      - Values already normalized to [0,1] is preferred (but not required).
    """
    rng = np.random.default_rng(seed)

    feature_dicts = [precipitation_data, topography_data, land_subsidence_data, land_use_cover_data]
    target_dict = flood_depth_data

    keys = _common_keys(feature_dicts + [target_dict])
    if len(keys) == 0:
        raise ValueError("No common filenames across the provided dictionaries.")

    # Preload arrays per tile into memory (optional; adjust if memory is tight)
    tiles = []
    for k in keys:
        feat_arrays = [
            _first_band(precipitation_data[k]),
            _first_band(topography_data[k]),
            _first_band(land_subsidence_data[k]),
            _first_band(land_use_cover_data[k]),
        ]
        target_array = _first_band(target_dict[k])

        # sanity check same shape
        H, W = target_array.shape
        for fa in feat_arrays:
            if fa.shape != (H, W):
                raise ValueError(f"Shape mismatch for key '{k}': feature {fa.shape} vs target {(H, W)}")

        valid = _valid_mask(feat_arrays + [target_array])
        tiles.append((feat_arrays, target_array, valid))

    # generator that yields random patches across all tiles
    def gen():
        for (feat_arrays, target_array, valid) in tiles:
            H, W = target_array.shape
            # Erode valid mask so patches fit
            pad = patch_size - 1
            # compute valid coordinates where a full patch can exist
            valid_inner = valid.copy()
            if pad > 0:
                valid_inner[:patch_size//2, :] = False
                valid_inner[-(patch_size - patch_size//2):, :] = False
                valid_inner[:, :patch_size//2] = False
                valid_inner[:, -(patch_size - patch_size//2):] = False

            ys, xs = np.where(valid_inner)
            if len(ys) == 0:
                continue

            # sample patches
            n_samples = samples_per_tile
            idxs = rng.integers(0, len(ys), size=n_samples)

            for i in idxs:
                cy, cx = int(ys[i]), int(xs[i])
                y0 = cy - patch_size//2
                x0 = cx - patch_size//2
                y1 = y0 + patch_size
                x1 = x0 + patch_size

                # stack features as channels
                patch_feats = np.stack([fa[y0:y1, x0:x1] for fa in feat_arrays], axis=-1)  # (H,W,C)
                patch_tgt = target_array[y0:y1, x0:x1][..., None]  # (H,W,1)

                # filter if any NaN slipped in
                if not (np.isfinite(patch_feats).all() and np.isfinite(patch_tgt).all()):
                    continue

                yield patch_feats.astype(np.float32), patch_tgt.astype(np.float32)

    ds = tf.data.Dataset.from_generator(
        gen,
        output_signature=(
            tf.TensorSpec(shape=(patch_size, patch_size, 4), dtype=tf.float32),
            tf.TensorSpec(shape=(patch_size, patch_size, 1), dtype=tf.float32),
        ),
    )

    if shuffle:
        ds = ds.shuffle(buffer_size=512, seed=seed, reshuffle_each_iteration=True)

    ds = ds.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return ds

# VI. BUILD CNN MODEL 
def build_flood_depth_cnn(input_channels: int = 4, base_filters: int = 32) -> keras.Model:
    """
    Small fully convolutional CNN for per-pixel flood depth regression.
    Input: (H, W, C), Output: (H, W, 1)
    """
    inp = layers.Input(shape=(None, None, input_channels))

    x = layers.Conv2D(base_filters, 3, padding="same", activation="relu")(inp)
    x = layers.Conv2D(base_filters, 3, padding="same", activation="relu")(x)
    x = layers.MaxPool2D()(x)

    x = layers.Conv2D(base_filters * 2, 3, padding="same", activation="relu")(x)
    x = layers.Conv2D(base_filters * 2, 3, padding="same", activation="relu")(x)
    x = layers.MaxPool2D()(x)

    x = layers.Conv2D(base_filters * 4, 3, padding="same", activation="relu")(x)
    x = layers.Conv2D(base_filters * 4, 3, padding="same", activation="relu")(x)

    # upsample back to input resolution
    x = layers.UpSampling2D()(x)
    x = layers.Conv2D(base_filters * 2, 3, padding="same", activation="relu")(x)
    x = layers.UpSampling2D()(x)
    x = layers.Conv2D(base_filters, 3, padding="same", activation="relu")(x)

    out = layers.Conv2D(1, 1, padding="same", activation="linear")(x)  # regression

    model = keras.Model(inp, out)
    model.compile(
        optimizer=keras.optimizers.Adam(1e-3),
        loss="mse",
        metrics=[keras.metrics.MeanAbsoluteError(name="mae"), keras.metrics.RootMeanSquaredError(name="rmse")],
    )
    return model

# VII. DEFINE HYPER PARAMETER 
train_ds = build_patch_dataset(
    precipitation_data=precipitation_data,
    flood_depth_data=flood_depth_data,  # target
    topography_data=topography_data,
    land_subsidence_data=land_subsidence_data,
    land_use_cover_data=land_use_cover_data,
    patch_size=64,
    samples_per_tile=96,   # increase for more samples
    batch_size=8,
    shuffle=True,
    seed=42,
)

val_ds = build_patch_dataset(
    precipitation_data=precipitation_data,
    flood_depth_data=flood_depth_data,
    topography_data=topography_data,
    land_subsidence_data=land_subsidence_data,
    land_use_cover_data=land_use_cover_data,
    patch_size=64,
    samples_per_tile=16,
    batch_size=8,
    shuffle=False,
    seed=777,
)

model = build_flood_depth_cnn(input_channels=4, base_filters=32)
model.summary()

# VIII. TRAIN DATASET
callbacks = [
    keras.callbacks.ReduceLROnPlateau(monitor="val_rmse", factor=0.5, patience=3, verbose=1),
    keras.callbacks.EarlyStopping(monitor="val_rmse", patience=8, restore_best_weights=True, verbose=1),
]
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=30,
    callbacks=callbacks,
)

# IX. SET INFERENCE 
def predict_full_tile(
    precipitation_data, topography_data, land_subsidence_data, land_use_cover_data,
    key: str
) -> np.ndarray:
    """
    Predict flood depth on a full tile by key. Returns (H, W) array.
    """
    feats = [
        _first_band(precipitation_data[key]),
        _first_band(topography_data[key]),
        _first_band(land_subsidence_data[key]),
        _first_band(land_use_cover_data[key]),
    ]
    H, W = feats[0].shape
    X = np.stack(feats, axis=-1).astype(np.float32)  # (H,W,4)

    # add batch dim
    pred = model.predict(X[None, ...], verbose=0)[0, ...]  # (H,W,1)
    return pred[..., 0]
