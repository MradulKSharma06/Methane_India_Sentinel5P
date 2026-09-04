"""
03_hotspot_landcover_mine_overlay.py
====================================
Purpose:
    Overlays vectorized methane hotspot polygons against:
    - Global Coal Mine Tracker (identifying co-located opencast/underground coal mines).
    - ESA WorldCover 10m classes (quantifying percentage cropland, urban, and wetland).
    - NASA FIRMS fire radiative power (identifying post-monsoon biomass burning episodes).
    - Calculates wind-direction offset relative to candidate emission centers.
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Overlay hotspots with mines, landcover, and fires.")
    parser.add_argument("--hotspots_shp", default="02_processed_data/vector_hotspots/CH4_Hotspots_India_2020-2025_Sigma2.shp")
    parser.add_argument("--output_dir", default="02_processed_data/attribution")
    args = parser.parse_args()

    logging.info(f"Overlays initiated for hotspots in {args.hotspots_shp}...")

if __name__ == "__main__":
    main()
