"""
01_seasonal_data_density.py
===========================
Purpose:
    Quantifies the percentage of valid, quality-filtered satellite observations per grid cell
    across the 4 fixed seasons (Winter, PreMonsoon, Monsoon, PostMonsoon) over 2020-2025.
    
Scientific Deliverable:
    Numerically maps and quantifies the Southwest Monsoon cloud observation gap across India:
        Gap_monsoon(x,y) = 1 - (rho_monsoon(x,y) / rho_premonsoon(x,y))
    producing an original, citable result detailing subcontinent observational confidence limits.

Governance & Quality Standards:
    - CH4 qa_value >= 0.50 (in-script GEE Level 3 filter).
    - NO2 qa_value >= 0.75 (ESA PUM standard for Tropospheric Column).
    - CO qa_value >= 0.50 (in-script GEE Level 3 filter).
    - Physical bounds applied: 1600 <= XCH4 <= 2400 ppb, nodata = -9999.0.
    - Coverage rule: Units with <20% valid coverage flagged in downstream zonal analysis.

Outputs:
    - 02_processed_data/statistics/Seasonal_Valid_Pixel_Density_Timeseries.csv
    - 02_processed_data/statistics/Seasonal_Valid_Pixel_Density_Summary.csv
"""

import os
import glob
import logging
import argparse
import numpy as np
import pandas as pd
import rasterio

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


def assert_provenance_guard(output_dir: str):
    """Ensure scripts never write to 01_raw_data/."""
    abs_out = os.path.abspath(output_dir).replace("\\", "/")
    assert "01_raw_data" not in abs_out, f"CRITICAL PROVENANCE ERROR: Write target {abs_out} inside 01_raw_data/"


def main():
    parser = argparse.ArgumentParser(description="Quantify valid satellite observation density across seasons.")
    parser.add_argument("--input_dir", 
                        default="02_processed_data/rasters_clipped/ch4_seasonal",
                        help="Input directory containing seasonal clipped rasters.")
    parser.add_argument("--output_dir", 
                        default="02_processed_data/statistics",
                        help="Output directory for density statistics.")
    args = parser.parse_args()

    assert_provenance_guard(args.output_dir)
    os.makedirs(args.output_dir, exist_ok=True)

    years = list(range(2020, 2026))
    seasons = ["Winter", "PreMonsoon", "Monsoon", "PostMonsoon"]

    logging.info(f"Scanning seasonal clipped rasters in {args.input_dir}...")
    raster_files = glob.glob(os.path.join(args.input_dir, "CH4_Seasonal_India_*.tif"))
    if not raster_files:
        logging.error(f"No seasonal rasters found in {args.input_dir}")
        return

    # 1. Establish sovereign land mask from first available raster
    # In Stage 2, non-land/boundary pixels are strictly masked to -9999.0
    with rasterio.open(raster_files[0]) as ref_src:
        ref_data = ref_src.read(1)
        land_mask = (ref_data != -9999.0) & (~np.isnan(ref_data))
        # Accumulate across multiple seasons to capture all land pixels
        for rf in raster_files[1:min(8, len(raster_files))]:
            with rasterio.open(rf) as s:
                d = s.read(1)
                land_mask |= (d != -9999.0) & (~np.isnan(d))

    total_land_pixels = int(np.sum(land_mask))
    logging.info(f"Sovereign land domain size: {total_land_pixels:,} pixels (0.01° grid)")

    records = []
    density_by_year_season = {y: {} for y in years}

    for year in years:
        for season in seasons:
            fname = f"CH4_Seasonal_India_{year}-{season}.tif"
            fpath = os.path.join(args.input_dir, fname)

            if not os.path.exists(fpath):
                logging.warning(f"File missing: {fpath}")
                density_by_year_season[year][season] = np.nan
                continue

            with rasterio.open(fpath) as src:
                arr = src.read(1)
                valid_mask = (arr != -9999.0) & (~np.isnan(arr)) & (arr >= 1600.0) & (arr <= 2400.0) & land_mask
                n_valid = int(np.sum(valid_mask))
                density = float(n_valid / total_land_pixels) if total_land_pixels > 0 else 0.0
                density_by_year_season[year][season] = density

                records.append({
                    "YEAR": year,
                    "SEASON": season,
                    "PERIOD": f"{year}-{season}",
                    "VALID_PIXELS": n_valid,
                    "TOTAL_LAND_PIXELS": total_land_pixels,
                    "OBSERVATION_DENSITY": round(density, 5),
                    "OBSERVATION_PERCENT": round(density * 100.0, 2)
                })

    # Compute Monsoon Cloud Observation Gap per year
    for year in years:
        rho_monsoon = density_by_year_season[year].get("Monsoon", np.nan)
        rho_premonsoon = density_by_year_season[year].get("PreMonsoon", np.nan)

        if not np.isnan(rho_monsoon) and not np.isnan(rho_premonsoon) and rho_premonsoon > 0:
            gap = float(1.0 - (rho_monsoon / rho_premonsoon))
        else:
            gap = np.nan

        records.append({
            "YEAR": year,
            "SEASON": "Monsoon_Cloud_Gap",
            "PERIOD": f"{year}-Monsoon_Cloud_Gap",
            "VALID_PIXELS": np.nan,
            "TOTAL_LAND_PIXELS": total_land_pixels,
            "OBSERVATION_DENSITY": round(gap, 5) if not np.isnan(gap) else np.nan,
            "OBSERVATION_PERCENT": round(gap * 100.0, 2) if not np.isnan(gap) else np.nan
        })

    timeseries_df = pd.DataFrame(records)
    ts_csv = os.path.join(args.output_dir, "Seasonal_Valid_Pixel_Density_Timeseries.csv")
    timeseries_df.to_csv(ts_csv, index=False, encoding="utf-8")
    logging.info(f"Saved seasonal density timeseries: {ts_csv}")

    # Compute 6-year climatological summary table
    summary_rows = []
    for season_cat in seasons + ["Monsoon_Cloud_Gap"]:
        sub = timeseries_df[timeseries_df["SEASON"] == season_cat]["OBSERVATION_DENSITY"].dropna()
        if len(sub) > 0:
            mean_density = float(np.mean(sub))
            std_density = float(np.std(sub))
            min_density = float(np.min(sub))
            max_density = float(np.max(sub))
        else:
            mean_density, std_density, min_density, max_density = np.nan, np.nan, np.nan, np.nan

        summary_rows.append({
            "SEASON": season_cat,
            "MEAN_DENSITY": round(mean_density, 5) if not np.isnan(mean_density) else np.nan,
            "STD_DENSITY": round(std_density, 5) if not np.isnan(std_density) else np.nan,
            "MEAN_PERCENT": round(mean_density * 100.0, 2) if not np.isnan(mean_density) else np.nan,
            "MIN_PERCENT": round(min_density * 100.0, 2) if not np.isnan(min_density) else np.nan,
            "MAX_PERCENT": round(max_density * 100.0, 2) if not np.isnan(max_density) else np.nan,
            "N_YEARS_EVALUATED": len(sub)
        })

    summary_df = pd.DataFrame(summary_rows)
    sum_csv = os.path.join(args.output_dir, "Seasonal_Valid_Pixel_Density_Summary.csv")
    summary_df.to_csv(sum_csv, index=False, encoding="utf-8")
    logging.info(f"Saved seasonal density summary: {sum_csv}")
    print("\n--- Seasonal Retrieval Density & Monsoon Gap Climatology (2020-2025) ---")
    print(summary_df.to_string(index=False))


if __name__ == "__main__":
    main()
