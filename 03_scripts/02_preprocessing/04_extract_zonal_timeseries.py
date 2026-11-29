"""
04_extract_zonal_timeseries.py
==============================
Purpose:
    Agent C implementation in Stage 3 Analytical Preprocessing.
    Extracts monthly and seasonal zonal summary statistics (mean, median, std, min, max,
    poly_pixels, valid_pixels, coverage_fraction, status) across all 641 Census 2011 districts
    and 36 States/UTs of India.

CRITICAL INTEGRITY RULES:
    1. EXCLUSIVELY uses Census 2011 boundaries (641 districts). Strictly asserts against Census 2001.
    2. Enforces compound primary key generation: COMP_KEY = ST_CEN_CD + "_" + DT_CEN_CD.
    3. Mandatory 20% valid spatial coverage rule: Any unit with valid_pixel_fraction < 0.20
       is tagged: status = "EXCLUDED_BELOW_COVERAGE_THRESHOLD" with mean/median/std set to NaN.
       This systematically protects glaciated Himalayan regions (Sikkim, Ladakh) from micro-valley sampling bias.
    4. Input source: Reads exclusively from 02_processed_data/rasters_clipped/!

Outputs:
    - 02_processed_data/tabular_time_series/CH4_TimeSeries_Seasonal_Districts_2020-2025.csv
    - 02_processed_data/tabular_time_series/CH4_TimeSeries_Monthly_Districts_2020-2025.csv
    - 02_processed_data/tabular_time_series/CH4_TimeSeries_Seasonal_States_2020-2025.csv

Usage:
    python 03_scripts/02_preprocessing/04_extract_zonal_timeseries.py --sample_test
    python 03_scripts/02_preprocessing/04_extract_zonal_timeseries.py
"""

import os
import sys
import glob
import logging
import argparse
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
import rasterio.features

MIN_COVERAGE_THRESHOLD = 0.20
EXPECTED_DISTRICTS_COUNT = 641
NODATA_VAL = -9999.0
VALID_MIN_CH4 = 1600.0
VALID_MAX_CH4 = 2400.0

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [Agent-C] %(message)s"
)
logger = logging.getLogger("extract_zonal")


def load_census_2011_districts(shp_path: str):
    """Loads Census 2011 shapefile and enforces 641-district validation and compound key."""
    assert os.path.exists(shp_path), f"Districts shapefile not found: {shp_path}"
    assert "2001" not in shp_path, "CRITICAL ERROR: Census 2001 boundaries must NOT be used!"
    
    gdf = gpd.read_file(shp_path)
    assert len(gdf) == EXPECTED_DISTRICTS_COUNT, (
        f"Expected {EXPECTED_DISTRICTS_COUNT} Census 2011 districts, got {len(gdf)}!"
    )
    
    # Generate validated compound key
    gdf["COMP_KEY"] = gdf["ST_CEN_CD"].astype(str) + "_" + gdf["DT_CEN_CD"].astype(str)
    assert gdf["COMP_KEY"].nunique() == EXPECTED_DISTRICTS_COUNT, (
        "Duplicate compound keys detected in Census 2011 shapefile!"
    )
    
    logger.info(f"Loaded and verified Census 2011 shapefile: {len(gdf)} unique districts with compound keys.")
    return gdf


def rasterize_districts(gdf: gpd.GeoDataFrame, transform, out_shape: tuple):
    """Rasterizes district boundaries onto reference grid once for blazingly fast vectorized extraction."""
    shapes = ((geom, i + 1) for i, geom in enumerate(gdf.geometry))
    dist_grid = rasterio.features.rasterize(
        shapes,
        out_shape=out_shape,
        transform=transform,
        fill=0,
        dtype="int32"
    )
    poly_pixel_counts = np.bincount(dist_grid.ravel(), minlength=len(gdf) + 1)
    return dist_grid, poly_pixel_counts


def process_raster_zonal(arr: np.ndarray, dist_grid: np.ndarray, poly_pixel_counts: np.ndarray, gdf: gpd.GeoDataFrame, period_name: str):
    """Extracts district zonal stats from a single raster using vectorized NumPy indexing."""
    n_units = len(gdf)
    valid_mask = (dist_grid > 0) & (arr != NODATA_VAL) & (~np.isnan(arr)) & (arr >= VALID_MIN_CH4) & (arr <= VALID_MAX_CH4)
    
    valid_counts = np.bincount(dist_grid[valid_mask], minlength=n_units + 1)
    
    rows = []
    for i in range(1, n_units + 1):
        idx = i - 1
        poly_px = int(poly_pixel_counts[i])
        valid_px = int(valid_counts[i])
        
        cov_frac = (valid_px / poly_px) if poly_px > 0 else 0.0
        comp_key = gdf.at[idx, "COMP_KEY"]
        dist_nm = gdf.at[idx, "DISTRICT"]
        st_nm = gdf.at[idx, "ST_NM"]

        if cov_frac < MIN_COVERAGE_THRESHOLD or valid_px == 0:
            status = "EXCLUDED_BELOW_COVERAGE_THRESHOLD"
            mean_val = np.nan
            median_val = np.nan
            std_val = np.nan
            min_val = np.nan
            max_val = np.nan
        else:
            status = "VALID"
            cell_vals = arr[(dist_grid == i) & valid_mask]
            mean_val = float(np.mean(cell_vals))
            median_val = float(np.median(cell_vals))
            std_val = float(np.std(cell_vals))
            min_val = float(np.min(cell_vals))
            max_val = float(np.max(cell_vals))

        rows.append({
            "COMP_KEY": comp_key,
            "ST_CEN_CD": gdf.at[idx, "ST_CEN_CD"],
            "DT_CEN_CD": gdf.at[idx, "DT_CEN_CD"],
            "DISTRICT": dist_nm,
            "ST_NM": st_nm,
            "PERIOD": period_name,
            "STATUS": status,
            "POLY_PIXELS": poly_px,
            "VALID_PIXELS": valid_px,
            "COVERAGE_FRAC": round(cov_frac, 6),
            "MEAN_XCH4_PPB": round(mean_val, 3) if not np.isnan(mean_val) else np.nan,
            "MEDIAN_XCH4_PPB": round(median_val, 3) if not np.isnan(median_val) else np.nan,
            "STD_XCH4_PPB": round(std_val, 3) if not np.isnan(std_val) else np.nan,
            "MIN_XCH4_PPB": round(min_val, 3) if not np.isnan(min_val) else np.nan,
            "MAX_XCH4_PPB": round(max_val, 3) if not np.isnan(max_val) else np.nan
        })

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description="Agent C: Zonal time series extraction with Himalayan coverage gating.")
    parser.add_argument("--districts_shp", default="01_raw_data/boundaries/Districts/Census_2011/2011_Dist.shp")
    parser.add_argument("--clipped_dir", default="02_processed_data/rasters_clipped")
    parser.add_argument("--output_dir", default="02_processed_data/tabular_time_series")
    parser.add_argument("--sample_test", action="store_true", help="Run in sample mode on 2 districts (1 normal, 1 Himalayan)")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    gdf = load_census_2011_districts(args.districts_shp)

    seasonal_files = sorted(glob.glob(os.path.join(args.clipped_dir, "ch4_seasonal", "CH4_Seasonal_India_*.tif")))
    monthly_files = sorted(glob.glob(os.path.join(args.clipped_dir, "ch4_monthly", "CH4_Monthly_India_*.tif")))

    assert len(seasonal_files) > 0, "No seasonal clipped rasters found!"

    # Read reference geometry from first file
    with rasterio.open(seasonal_files[0]) as ref_src:
        transform = ref_src.transform
        shape = ref_src.shape

    logger.info("Rasterizing 641 district boundaries onto target grid...")
    dist_grid, poly_pixel_counts = rasterize_districts(gdf, transform, shape)

    if args.sample_test:
        logger.info("[SAMPLE TEST MODE] Running on 1 season (2023-Winter) and auditing 2 target districts.")
        test_file = [f for f in seasonal_files if "2023-Winter" in f][0]
        with rasterio.open(test_file) as src:
            arr = src.read(1)
        period_nm = os.path.basename(test_file).replace(".tif", "").split("_")[-1]
        df_sample = process_raster_zonal(arr, dist_grid, poly_pixel_counts, gdf, period_nm)
        
        # Audit high-coverage district (Varanasi: ST=9, DT=65) and Himalayan (East Sikkim: ST=11, DT=2)
        varanasi = df_sample[df_sample["DISTRICT"] == "Varanasi"].iloc[0]
        sikkim = df_sample[df_sample["ST_NM"] == "Sikkim"].iloc[0]
        
        logger.info(f"High-Coverage Sample: {varanasi['DISTRICT']} ({varanasi['ST_NM']}) | Cov: {varanasi['COVERAGE_FRAC']*100:.1f}% | Status: {varanasi['STATUS']} | Mean: {varanasi['MEAN_XCH4_PPB']} ppb")
        logger.info(f"Himalayan Sample: {sikkim['DISTRICT']} ({sikkim['ST_NM']}) | Cov: {sikkim['COVERAGE_FRAC']*100:.2f}% | Status: {sikkim['STATUS']} | Mean: {sikkim['MEAN_XCH4_PPB']}")
        assert varanasi["STATUS"] == "VALID", "Varanasi should be VALID!"
        assert sikkim["STATUS"] == "EXCLUDED_BELOW_COVERAGE_THRESHOLD", "Sikkim district should be EXCLUDED!"
        logger.info("[ASSERTION PASSED] Sample-test zonal gating verified successfully.")
        return

    # Process All Seasonal Files
    logger.info(f"Extracting zonal statistics across {len(seasonal_files)} seasonal composites...")
    seasonal_dfs = []
    for s_file in seasonal_files:
        period_nm = os.path.basename(s_file).replace(".tif", "").split("_")[-1]
        with rasterio.open(s_file) as src:
            arr = src.read(1)
        df_p = process_raster_zonal(arr, dist_grid, poly_pixel_counts, gdf, period_nm)
        seasonal_dfs.append(df_p)

    df_seasonal_all = pd.concat(seasonal_dfs, ignore_index=True)
    out_seasonal_csv = os.path.join(args.output_dir, "CH4_TimeSeries_Seasonal_Districts_2020-2025.csv")
    df_seasonal_all.to_csv(out_seasonal_csv, index=False)
    logger.info(f"Saved seasonal district time series to {out_seasonal_csv} ({len(df_seasonal_all):,} rows)")

    # Process All Monthly Files
    logger.info(f"Extracting zonal statistics across {len(monthly_files)} monthly composites...")
    monthly_dfs = []
    for m_file in monthly_files:
        period_nm = os.path.basename(m_file).replace(".tif", "").split("_")[-1]
        with rasterio.open(m_file) as src:
            arr = src.read(1)
        df_p = process_raster_zonal(arr, dist_grid, poly_pixel_counts, gdf, period_nm)
        monthly_dfs.append(df_p)

    df_monthly_all = pd.concat(monthly_dfs, ignore_index=True)
    out_monthly_csv = os.path.join(args.output_dir, "CH4_TimeSeries_Monthly_Districts_2020-2025.csv")
    df_monthly_all.to_csv(out_monthly_csv, index=False)
    logger.info(f"Saved monthly district time series to {out_monthly_csv} ({len(df_monthly_all):,} rows)")

    # State-level Zonal Aggregation
    logger.info("Computing State/UT seasonal aggregations...")
    df_state = df_seasonal_all[df_seasonal_all["STATUS"] == "VALID"].groupby(["ST_NM", "PERIOD"]).agg(
        STATE_MEAN_XCH4=("MEAN_XCH4_PPB", "mean"),
        VALID_DISTRICTS_COUNT=("DISTRICT", "count"),
        TOTAL_VALID_PIXELS=("VALID_PIXELS", "sum")
    ).reset_index()
    out_state_csv = os.path.join(args.output_dir, "CH4_TimeSeries_Seasonal_States_2020-2025.csv")
    df_state.to_csv(out_state_csv, index=False)
    logger.info(f"Saved state seasonal time series to {out_state_csv}")

    logger.info("=== AGENT C TASKS COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()


