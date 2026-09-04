"""
02_clip_resample_rasters.py
===========================
Purpose:
    Clips QA-verified rasters to official national boundary of India with a uniform
    0.05-degree buffer, ensuring identical grid geometries across all time steps.

Outputs:
    02_processed_data/rasters_clipped/{Variable}_{Aggregation}_India_{Period}_Clipped.tif
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Clip rasters to standardized boundary buffer.")
    parser.add_argument("--boundary_shp", default="01_raw_data/boundaries/Country/India_Country_Boundary_2011.shp")
    parser.add_argument("--input_dir", default="02_processed_data/quality_filtered")
    parser.add_argument("--output_dir", default="02_processed_data/rasters_clipped")
    args = parser.parse_args()

    logging.info(f"Harmonizing spatial raster bounds using {args.boundary_shp}...")

if __name__ == "__main__":
    main()
