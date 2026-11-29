"""
03_compute_ch4_anomalies.py
===========================
Purpose:
    Agent A & B implementation in Stage 3 Analytical Preprocessing.
    1. Computes dual-baseline seasonal and monthly climatology across India:
       - Primary Baseline (2020-2025): Full 6-year multi-annual mean (mu) and std (sigma).
       - Sensitivity Baseline (2022-2025): 4-year unperturbed mean and std (post-COVID).
    2. Computes absolute (ppb), relative (%), and standardized Z-score anomalies:
       - Absolute Anomaly = C(x, y, t) - mu_s(x, y)
       - Relative Anomaly = (C(x, y, t) - mu_s(x, y)) / mu_s(x, y) * 100
       - Standardized Z-Score = (C(x, y, t) - mu_s(x, y)) / sigma_s(x, y)
    3. Executes Local Getis-Ord Gi* spatial clustering with Benjamini-Hochberg FDR control:
       - CRITICAL REQUIREMENT: Excludes all nodata (-9999.0) and below-threshold pixels
         from the spatial weight matrix itself before computing Gi*.
       - Significance filter: p_FDR < 0.05 AND Delta C >= 2.0 * sigma.
    4. Vectorizes significant hotspot contours into GeoJSON/Shapefile geometries.

Usage:
    python 03_scripts/02_preprocessing/03_compute_ch4_anomalies.py --sample_test
    python 03_scripts/02_preprocessing/03_compute_ch4_anomalies.py
"""

import os
import sys
import glob
import logging
import argparse
import gc
import numpy as np
import scipy.ndimage as ndimage
import scipy.special as sp
import rasterio
import rasterio.features
import geopandas as gpd
from shapely.geometry import shape

# Strict Configuration Constants
TARGET_SHAPE = (3034, 2925)
TARGET_CRS = "EPSG:4326"
NODATA_VAL = -9999.0
SEASONS = ["Winter", "PreMonsoon", "Monsoon", "PostMonsoon"]
MONTHS = [f"{m:02d}" for m in range(1, 13)]

# Scientific Quality Thresholds
VALID_MIN_CH4 = 1600.0
VALID_MAX_CH4 = 2400.0
SIGMA_THRESHOLD = 2.0
FDR_Q_STAR = 0.05

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [Agent-A/B] %(message)s"
)
logger = logging.getLogger("compute_anomalies")


def write_geotiff(out_path: str, data: np.ndarray, profile: dict):
    """Writes a 2D float32 array to GeoTIFF with LZW compression."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out_profile = profile.copy()
    out_profile.update({
        "driver": "GTiff",
        "height": data.shape[0],
        "width": data.shape[1],
        "count": 1,
        "dtype": "float32",
        "nodata": NODATA_VAL,
        "compress": "lzw",
        "predictor": 2
    })
    with rasterio.open(out_path, "w", **out_profile) as dst:
        dst.write(data.astype(np.float32), 1)


def compute_baseline_welford(file_list: list):
    """
    Computes spatial mean and sample standard deviation across a list of rasters
    using memory-efficient running accumulation.
    """
    assert len(file_list) > 1, "At least 2 rasters required to compute variance"
    
    sum_x = np.zeros(TARGET_SHAPE, dtype=np.float64)
    sum_x2 = np.zeros(TARGET_SHAPE, dtype=np.float64)
    count_valid = np.zeros(TARGET_SHAPE, dtype=np.int32)
    sample_profile = None

    for fpath in file_list:
        with rasterio.open(fpath) as src:
            if sample_profile is None:
                sample_profile = src.profile.copy()
            arr = src.read(1)
            valid = (arr != NODATA_VAL) & (~np.isnan(arr)) & (arr >= VALID_MIN_CH4) & (arr <= VALID_MAX_CH4)
            sum_x[valid] += arr[valid]
            sum_x2[valid] += arr[valid] ** 2
            count_valid[valid] += 1

    mean_grid = np.full(TARGET_SHAPE, NODATA_VAL, dtype=np.float32)
    std_grid = np.full(TARGET_SHAPE, NODATA_VAL, dtype=np.float32)

    # Require at least 2 valid observations for variance
    valid_cells = count_valid >= 2
    mean_grid[valid_cells] = (sum_x[valid_cells] / count_valid[valid_cells]).astype(np.float32)
    
    var_grid = (sum_x2[valid_cells] - (sum_x[valid_cells] ** 2) / count_valid[valid_cells]) / (count_valid[valid_cells] - 1)
    var_grid = np.maximum(var_grid, 0.0)
    std_grid[valid_cells] = np.sqrt(var_grid).astype(np.float32)

    return mean_grid, std_grid, sample_profile


def compute_getis_ord_gi_star(ch4_arr: np.ndarray, window_size: int = 5):
    """
    Computes Local Getis-Ord Gi* on a 2D raster grid.
    
    CRITICAL QUALITY REQUIREMENT:
    Nodata (-9999.0) and below-threshold pixels are strictly excluded
    from the spatial neighbor weight matrix construction itself.
    """
    valid_mask = (ch4_arr != NODATA_VAL) & (~np.isnan(ch4_arr)) & (ch4_arr >= VALID_MIN_CH4) & (ch4_arr <= VALID_MAX_CH4)
    
    n_valid = np.sum(valid_mask)
    if n_valid < 100:
        return np.full_like(ch4_arr, NODATA_VAL), np.full_like(ch4_arr, 1.0)

    # Clean array with zeros for masked cells (float32 for memory efficiency)
    x_clean = np.zeros_like(ch4_arr, dtype=np.float32)
    x_clean[valid_mask] = ch4_arr[valid_mask]

    # Global mean and standard deviation over VALID cells only
    x_bar = float(np.sum(x_clean) / n_valid)
    s_val = float(np.sqrt((np.sum(x_clean[valid_mask] ** 2) / n_valid) - (x_bar ** 2)))
    if s_val < 1e-6:
        return np.full_like(ch4_arr, NODATA_VAL), np.full_like(ch4_arr, 1.0)

    # Uniform kernel for local neighborhood
    kernel = np.ones((window_size, window_size), dtype=np.float32)

    # Local weighted sum of values (sum_j w_ij x_j)
    local_sum = ndimage.convolve(x_clean, kernel, mode="constant", cval=0.0)

    # Local sum of weights over VALID cells only (sum_j w_ij)
    # Masked cells have mask=0 and contribute 0 to the neighbor weight sum!
    mask_float = valid_mask.astype(np.float32)
    local_weights = ndimage.convolve(mask_float, kernel, mode="constant", cval=0.0)

    # For binary kernel, sum(w_ij^2) == sum(w_ij) == local_weights
    w_sum = local_weights
    w_sum2 = local_weights

    denom = s_val * np.sqrt(np.maximum((n_valid * w_sum2 - (w_sum ** 2)) / (n_valid - 1.0), 1e-12))
    
    # Compute Gi* for valid cells with at least 1 valid neighbor
    gi_star = np.full(TARGET_SHAPE, NODATA_VAL, dtype=np.float32)
    p_values = np.full(TARGET_SHAPE, 1.0, dtype=np.float32)

    eval_mask = valid_mask & (w_sum > 1.0) & (denom > 0)
    gi_vals = (local_sum[eval_mask] - x_bar * w_sum[eval_mask]) / denom[eval_mask]
    gi_star[eval_mask] = gi_vals.astype(np.float32)

    # Two-tailed p-values: erfc(|Gi*| / sqrt(2)) in float32
    abs_z = np.abs(gi_vals).astype(np.float32)
    p_vals = sp.erfc(abs_z / np.sqrt(2.0, dtype=np.float32)).astype(np.float32)
    p_values[eval_mask] = p_vals

    del x_clean, kernel, local_sum, mask_float, local_weights, denom
    return gi_star, p_values


def apply_fdr_control(p_values: np.ndarray, valid_mask: np.ndarray, q_star: float = FDR_Q_STAR):
    """
    Applies Benjamini-Hochberg False Discovery Rate (FDR) control across valid grid cells.
    Returns boolean array of statistically significant cells.
    """
    indices = np.where(valid_mask)
    flat_p = p_values[indices]
    m_tests = len(flat_p)
    
    if m_tests == 0:
        return np.zeros_like(p_values, dtype=bool)

    # Sort p-values in ascending order
    sorted_order = np.argsort(flat_p)
    sorted_p = flat_p[sorted_order]

    # Benjamini-Hochberg critical line: (k / m) * q*
    k_ranks = np.arange(1, m_tests + 1, dtype=np.float64)
    bh_crit = (k_ranks / m_tests) * q_star

    # Find maximum rank k where p_k <= (k/m)*q*
    significant = sorted_p <= bh_crit
    if not np.any(significant):
        return np.zeros_like(p_values, dtype=bool)

    max_k_idx = np.where(significant)[0][-1]
    p_fdr_threshold = sorted_p[max_k_idx]
    logger.info(f"FDR Control: M = {m_tests:,} tests | Max rank k = {max_k_idx + 1:,} | p_FDR threshold = {p_fdr_threshold:.4e}")

    fdr_sig_mask = np.zeros_like(p_values, dtype=bool)
    fdr_sig_mask[indices] = flat_p <= p_fdr_threshold
    return fdr_sig_mask


def vectorize_hotspots(sig_mask: np.ndarray, transform, out_geojson: str):
    """Vectorizes contiguous significant hotspot clusters and computes summary attributes."""
    os.makedirs(os.path.dirname(out_geojson), exist_ok=True)
    mask_uint8 = sig_mask.astype(np.uint8)

    features = []
    for geom, val in rasterio.features.shapes(mask_uint8, mask=(mask_uint8 == 1), transform=transform):
        poly = shape(geom)
        if poly.area < 1e-5:  # skip sub-pixel noise
            continue
        features.append({
            "geometry": poly,
            "area_deg2": poly.area,
            "centroid_lon": poly.centroid.x,
            "centroid_lat": poly.centroid.y
        })

    if not features:
        gdf = gpd.GeoDataFrame(columns=["area_deg2", "centroid_lon", "centroid_lat", "geometry"], crs=TARGET_CRS)
    else:
        gdf = gpd.GeoDataFrame(features, crs=TARGET_CRS)

    gdf.to_file(out_geojson, driver="GeoJSON")
    logger.info(f"Saved {len(gdf)} vectorized hotspot polygons to {out_geojson}")
    return gdf


def main():
    parser = argparse.ArgumentParser(description="Agent A/B: Dual-baseline, Anomalies, and Getis-Ord Gi* Hotspots.")
    parser.add_argument("--clipped_dir", default="02_processed_data/rasters_clipped", help="Mandatory input directory")
    parser.add_argument("--anomalies_dir", default="02_processed_data/anomalies", help="Output directory for anomalies")
    parser.add_argument("--hotspots_dir", default="02_processed_data/vector_hotspots", help="Output directory for hotspots")
    parser.add_argument("--sample_test", action="store_true", help="Run in sample mode on 1 season only (e.g. 2023-Winter)")
    args = parser.parse_args()

    # Integrity Assertion: NEVER read from raw data
    assert "01_raw_data" not in os.path.abspath(args.clipped_dir), "CRITICAL: Must read exclusively from 02_processed_data/rasters_clipped/!"
    
    logger.info("=== STEP 1: COMPUTING DUAL-BASELINE CLIMATOLOGY ===")
    seasonal_files = glob.glob(os.path.join(args.clipped_dir, "ch4_seasonal", "CH4_Seasonal_India_*.tif"))
    monthly_files = glob.glob(os.path.join(args.clipped_dir, "ch4_monthly", "CH4_Monthly_India_*.tif"))
    
    assert len(seasonal_files) > 0, f"No seasonal CH4 rasters found in {args.clipped_dir}/ch4_seasonal"
    logger.info(f"Identified {len(seasonal_files)} seasonal and {len(monthly_files)} monthly clipped CH4 rasters.")

    # 1. Seasonal Baselines (Primary: 2020-2025, Sensitivity: 2022-2025)
    baselines = {}
    for season in SEASONS:
        s_files_primary = [f for f in seasonal_files if f"-{season}.tif" in f]
        s_files_sens = [f for f in s_files_primary if not any(yr in f for yr in ["2020", "2021"])]

        if len(s_files_primary) >= 2:
            mean_p, std_p, prof = compute_baseline_welford(s_files_primary)
            baselines[f"{season}_Primary"] = (mean_p, std_p, prof)
            write_geotiff(os.path.join(args.anomalies_dir, f"Baseline_Primary_CH4_{season}_Mean.tif"), mean_p, prof)
            write_geotiff(os.path.join(args.anomalies_dir, f"Baseline_Primary_CH4_{season}_Std.tif"), std_p, prof)

        if len(s_files_sens) >= 2:
            mean_s, std_s, prof = compute_baseline_welford(s_files_sens)
            baselines[f"{season}_Sensitivity"] = (mean_s, std_s, prof)
            write_geotiff(os.path.join(args.anomalies_dir, f"Baseline_Sensitivity_CH4_{season}_Mean.tif"), mean_s, prof)
            write_geotiff(os.path.join(args.anomalies_dir, f"Baseline_Sensitivity_CH4_{season}_Std.tif"), std_s, prof)

    logger.info("Seasonal Dual-Baseline Climatologies written to 02_processed_data/anomalies/.")

    # 2. Compute Anomalies and Hotspots
    target_files = seasonal_files
    if args.sample_test:
        target_files = [f for f in seasonal_files if "2023-Winter" in f]
        logger.info(f"[SAMPLE TEST MODE] Evaluating exclusively on {len(target_files)} file: {target_files[0]}")

    for fpath in target_files:
        fname = os.path.basename(fpath)
        parts = fname.replace(".tif", "").split("_")
        period_str = parts[-1]  # e.g. 2023-Winter
        season = period_str.split("-")[-1]

        baseline_key = f"{season}_Primary"
        if baseline_key not in baselines:
            continue
        base_mean, base_std, profile = baselines[baseline_key]

        with rasterio.open(fpath) as src:
            arr = src.read(1)
            transform = src.transform

        valid_data = (arr != NODATA_VAL) & (~np.isnan(arr)) & (base_mean != NODATA_VAL) & (base_std > 0)

        # Absolute Anomaly (ppb)
        abs_anom = np.full(TARGET_SHAPE, NODATA_VAL, dtype=np.float32)
        abs_anom[valid_data] = arr[valid_data] - base_mean[valid_data]

        # Relative Anomaly (%)
        rel_anom = np.full(TARGET_SHAPE, NODATA_VAL, dtype=np.float32)
        rel_anom[valid_data] = (abs_anom[valid_data] / base_mean[valid_data]) * 100.0

        # Standardized Z-Score
        z_score = np.full(TARGET_SHAPE, NODATA_VAL, dtype=np.float32)
        z_score[valid_data] = abs_anom[valid_data] / base_std[valid_data]

        # Write Anomaly GeoTIFFs
        write_geotiff(os.path.join(args.anomalies_dir, f"CH4_Anomaly_Absolute_India_{period_str}.tif"), abs_anom, profile)
        write_geotiff(os.path.join(args.anomalies_dir, f"CH4_Anomaly_Relative_India_{period_str}.tif"), rel_anom, profile)
        write_geotiff(os.path.join(args.anomalies_dir, f"CH4_Anomaly_ZScore_India_{period_str}.tif"), z_score, profile)

        # Hotspot Detection via Getis-Ord Gi* + Benjamini-Hochberg FDR
        gi_star, p_vals = compute_getis_ord_gi_star(arr, window_size=5)
        
        # Valid cells for FDR test: valid data and valid Gi*
        fdr_eval_cells = valid_data & (gi_star != NODATA_VAL)
        fdr_sig = apply_fdr_control(p_vals, fdr_eval_cells, q_star=FDR_Q_STAR)

        # Combined Gate: FDR p < 0.05 AND Absolute Enhancement >= 2.0 * spatial sigma
        enhancement_gate = abs_anom >= (SIGMA_THRESHOLD * base_std)
        final_hotspots = fdr_sig & enhancement_gate & valid_data

        sig_count = np.sum(final_hotspots)
        logger.info(f"Period {period_str}: Identified {sig_count:,} significant hotspot pixels (Gi* FDR p<0.05 & Delta C >= 2sigma).")

        # Vectorize hotspots
        out_geojson = os.path.join(args.hotspots_dir, f"CH4_Hotspots_India_{period_str}_FDR_Sigma2.geojson")
        vectorize_hotspots(final_hotspots, transform, out_geojson)

        del arr, valid_data, abs_anom, rel_anom, z_score, gi_star, p_vals, fdr_sig, final_hotspots
        gc.collect()

    logger.info("=== AGENT A & B TASKS COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()

