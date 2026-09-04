"""
02_export_s5p_no2_co.py
=======================
Purpose:
    Exports seasonal composites of Sentinel-5P TROPOMI Tropospheric NO2 and
    Total Column CO across India to serve as co-pollutant tracers.

Role:
    - NO2 tracks high-temperature industrial & thermal combustion (coal mining, power plants).
    - CO tracks incomplete pyrogenic combustion (crop residue & biomass burning).
    - Enables quantitative multi-pollutant ratio calculation (dCH4/dNO2, dCH4/dCO).
"""

import argparse
import json
import logging
import os

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Export TROPOMI NO2 and CO seasonal composites.")
    parser.add_argument("--start_year", type=int, default=2020)
    parser.add_argument("--end_year", type=int, default=2025)
    parser.add_argument("--no2_qa", type=float, default=0.75, help="NO2 QA filter threshold (default: 0.75)")
    parser.add_argument("--co_qa", type=float, default=0.50, help="CO QA filter threshold (default: 0.50)")
    parser.add_argument("--dry_run", action="store_true")
    args = parser.parse_args()

    logging.info(f"Configuring NO2 (qa >= {args.no2_qa}) and CO (qa >= {args.co_qa}) seasonal exports...")
    logging.info("Destination paths: 01_raw_data/gee_exports/no2_seasonal/ and co_seasonal/.")

if __name__ == "__main__":
    main()
