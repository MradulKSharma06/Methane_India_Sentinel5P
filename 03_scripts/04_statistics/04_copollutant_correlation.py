"""
04_copollutant_correlation.py
=============================
Purpose:
    Quantifies pixel-wise correlation coefficients (Pearson r, Spearman rho) and Reduced 
    Major Axis (RMA) enhancement ratios between column CH4 and co-pollutants (NO2 and CO)
    across all 24 seasons (2020-2025).

MANDATORY METHODOLOGICAL RULE - JOINT VALID-MASK INTERSECTION:
    Due to physical differences in retrieval physics (RemoTeC SWIR proxy for CH4 requiring
    cloud fraction < 0.01 vs. DOAS UV-VIS for NO2 tolerating cloud fraction <= 0.30 and
    SICOR for CO retrieving over clouds), CH4 has significantly fewer valid pixels during
    cloudy/monsoon periods compared to NO2/CO.
    
    Any bivariate statistic (Pearson r, Spearman rho, Enhancement Ratio dCH4/dNO2,
    Reduced Major Axis [RMA] regression) MUST strictly evaluate on the intersection of valid pixels:
        mask_joint = valid_ch4 & valid_copollutant
    Evaluating variables on asymmetric valid domains is strictly prohibited as it introduces
    severe sample-selection bias.

Outputs:
    - 02_processed_data/statistics/MultiPollutant_Correlation_Matrix.csv
"""

import os
import argparse
import logging
import numpy as np
import pandas as pd
import rasterio
from scipy import stats

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def assert_provenance_guard(output_path: str):
    """Ensure scripts never write to 01_raw_data/."""
    abs_out = os.path.abspath(output_path).replace("\\", "/")
    assert "01_raw_data" not in abs_out, f"CRITICAL PROVENANCE ERROR: Write target {abs_out} inside 01_raw_data/"


def compute_joint_valid_mask(ch4_data: np.ndarray, copollutant_data: np.ndarray, pollutant_type: str, nodata: float = -9999.0):
    """
    Constructs the joint boolean mask where both CH4 and the co-pollutant have valid,
    physically bounded, non-nodata, non-NaN observations.
    
    - CH4: Valid within [1600.0, 2400.0] ppb, not nodata, not NaN.
    - NO2: Valid non-nodata, non-NaN (permits near-zero/slightly negative background values).
    - CO: Valid strictly positive (> 0.0), not nodata, not NaN.
    """
    valid_ch4 = (ch4_data != nodata) & (~np.isnan(ch4_data)) & (ch4_data >= 1600.0) & (ch4_data <= 2400.0)

    if pollutant_type.upper() == "NO2":
        valid_co = (copollutant_data != nodata) & (~np.isnan(copollutant_data))
    elif pollutant_type.upper() == "CO":
        valid_co = (copollutant_data != nodata) & (~np.isnan(copollutant_data)) & (copollutant_data > 0.0)
    else:
        valid_co = (copollutant_data != nodata) & (~np.isnan(copollutant_data))

    return valid_ch4 & valid_co


def compute_intersected_correlation(ch4_data: np.ndarray, copollutant_data: np.ndarray, mask_joint: np.ndarray):
    """
    Computes Pearson r, Spearman rho, and Reduced Major Axis (RMA) regression strictly
    on the joint valid pixel intersection.
    """
    n_valid = int(np.sum(mask_joint))
    if n_valid < 30:
        return n_valid, np.nan, np.nan, np.nan, np.nan, np.nan, np.nan

    x = ch4_data[mask_joint].astype(np.float64)
    y = copollutant_data[mask_joint].astype(np.float64)

    # Pearson correlation
    pr_r, pr_p = stats.pearsonr(x, y)

    # Spearman rank correlation
    sr_rho, sr_p = stats.spearmanr(x, y)

    # Reduced Major Axis (RMA) regression slope: sign(r) * (std(y) / std(x))
    std_x = np.std(x, ddof=1)
    std_y = np.std(y, ddof=1)

    if std_x > 0:
        rma_slope = float(np.sign(pr_r) * (std_y / std_x))
        rma_intercept = float(np.mean(y) - rma_slope * np.mean(x))
    else:
        rma_slope, rma_intercept = np.nan, np.nan

    return n_valid, float(pr_r), float(pr_p), float(sr_rho), float(sr_p), rma_slope, rma_intercept


def main():
    parser = argparse.ArgumentParser(description="Compute co-pollutant correlation statistics.")
    parser.add_argument("--raster_dir", default="02_processed_data/rasters_clipped",
                        help="Directory containing harmonized clipped rasters.")
    parser.add_argument("--output_csv", default="02_processed_data/statistics/MultiPollutant_Correlation_Matrix.csv",
                        help="Output CSV path for correlation results.")
    args = parser.parse_args()

    assert_provenance_guard(args.output_csv)
    os.makedirs(os.path.dirname(os.path.abspath(args.output_csv)), exist_ok=True)

    years = list(range(2020, 2026))
    seasons = ["Winter", "PreMonsoon", "Monsoon", "PostMonsoon"]

    results = []
    logging.info("Computing multi-pollutant correlations across 24 seasons on joint valid masks...")

    for yr in years:
        for s in seasons:
            period = f"{yr}-{s}"

            ch4_file = os.path.join(args.raster_dir, "ch4_seasonal", f"CH4_Seasonal_India_{period}.tif")
            no2_file = os.path.join(args.raster_dir, "no2_seasonal", f"NO2_Seasonal_India_{period}.tif")
            co_file = os.path.join(args.raster_dir, "co_seasonal", f"CO_Seasonal_India_{period}.tif")

            if not os.path.exists(ch4_file):
                continue

            with rasterio.open(ch4_file) as src:
                ch4_arr = src.read(1)

            # 1. CH4 vs NO2 (Tropospheric Column)
            if os.path.exists(no2_file):
                with rasterio.open(no2_file) as src:
                    no2_arr = src.read(1)
                mask_no2 = compute_joint_valid_mask(ch4_arr, no2_arr, "NO2")
                n, pr, pp, sr, sp, rmas, rmai = compute_intersected_correlation(ch4_arr, no2_arr, mask_no2)
                results.append({
                    "PERIOD": period,
                    "YEAR": yr,
                    "SEASON": s,
                    "POLLUTANT_PAIR": "CH4_vs_NO2",
                    "N_VALID_JOINT": n,
                    "PEARSON_R": round(pr, 4) if not np.isnan(pr) else np.nan,
                    "PEARSON_P": round(pp, 6) if not np.isnan(pp) else np.nan,
                    "SPEARMAN_RHO": round(sr, 4) if not np.isnan(sr) else np.nan,
                    "SPEARMAN_P": round(sp, 6) if not np.isnan(sp) else np.nan,
                    "RMA_SLOPE": round(rmas, 6) if not np.isnan(rmas) else np.nan,
                    "RMA_INTERCEPT": round(rmai, 6) if not np.isnan(rmai) else np.nan
                })

            # 2. CH4 vs CO (Total Column)
            if os.path.exists(co_file):
                with rasterio.open(co_file) as src:
                    co_arr = src.read(1)
                mask_co = compute_joint_valid_mask(ch4_arr, co_arr, "CO")
                n, pr, pp, sr, sp, rmas, rmai = compute_intersected_correlation(ch4_arr, co_arr, mask_co)
                results.append({
                    "PERIOD": period,
                    "YEAR": yr,
                    "SEASON": s,
                    "POLLUTANT_PAIR": "CH4_vs_CO",
                    "N_VALID_JOINT": n,
                    "PEARSON_R": round(pr, 4) if not np.isnan(pr) else np.nan,
                    "PEARSON_P": round(pp, 6) if not np.isnan(pp) else np.nan,
                    "SPEARMAN_RHO": round(sr, 4) if not np.isnan(sr) else np.nan,
                    "SPEARMAN_P": round(sp, 6) if not np.isnan(sp) else np.nan,
                    "RMA_SLOPE": round(rmas, 6) if not np.isnan(rmas) else np.nan,
                    "RMA_INTERCEPT": round(rmai, 6) if not np.isnan(rmai) else np.nan
                })

    out_df = pd.DataFrame(results)
    out_df.to_csv(args.output_csv, index=False, encoding="utf-8")
    logging.info(f"Saved {len(out_df)} co-pollutant correlation records to {args.output_csv}")


if __name__ == "__main__":
    main()
