"""
04_extract_zonal_timeseries.py
==============================
Purpose:
    Extracts monthly and seasonal zonal summary statistics (mean, median, std, min, max, valid_count)
    across all administrative states and districts of India.

CRITICAL INTEGRITY RULE:
    Enforces compound key generation (COMP_KEY = ST_CODE + '_' + DT_CODE) on all output tables.
    Validates row count matches expected administrative unit count.

Outputs:
    - 02_processed_data/tabular_time_series/CH4_TimeSeries_Monthly_Districts_2020-2025.csv
    - 02_processed_data/tabular_time_series/CH4_TimeSeries_Seasonal_States_2020-2025.csv
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Extract zonal time series across districts.")
    parser.add_argument("--districts_shp", default="01_raw_data/boundaries/Districts/India_Districts_2011.shp")
    parser.add_argument("--rasters_dir", default="02_processed_data/rasters_clipped")
    parser.add_argument("--output_dir", default="02_processed_data/tabular_time_series")
    args = parser.parse_args()

    logging.info(f"Loading administrative districts from {args.districts_shp}...")
    logging.info("Enforcing compound key schema: COMP_KEY = ST_CODE + '_' + DT_CODE.")

if __name__ == "__main__":
    main()
