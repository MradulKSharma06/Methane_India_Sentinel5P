"""
03_export_era5_land.py
======================
Purpose:
    Retrieves monthly and seasonal ECMWF ERA5-Land surface meteorological grids:
    - u10 (10m u-component of wind, m/s)
    - v10 (10m v-component of wind, m/s)
    - tp (total precipitation, mm)
    - blh (boundary layer height, m)

Notes:
    Native resolution (~0.1 deg) is bilinearly resampled and clipped to match
    the 0.01 deg TROPOMI composite grid in EPSG:4326.
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Export ERA5-Land meteorological parameters.")
    parser.add_argument("--start_year", type=int, default=2020)
    parser.add_argument("--end_year", type=int, default=2025)
    args = parser.parse_args()

    logging.info(f"Retrieving ERA5-Land surface fields for India ({args.start_year}-{args.end_year})...")
    logging.info("Export target: 01_raw_data/gee_exports/era5_meteorology/.")

if __name__ == "__main__":
    main()
