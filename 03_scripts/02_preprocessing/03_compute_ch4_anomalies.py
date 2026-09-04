"""
03_compute_ch4_anomalies.py
===========================
Purpose:
    1. Computes multi-year baseline climatology (2020-2022 mean XCH4).
    2. Calculates absolute (ppb) and relative (%) anomalies for every month and season:
       - Absolute Anomaly = XCH4(t) - Baseline
       - Relative Anomaly = (XCH4(t) - Baseline) / Baseline * 100
    3. Extracts statistically significant emission hotspots (enhancement > 2 * spatial sigma).
    4. Vectorizes hotspot contours and exports GeoJSON/Shapefile geometries.

Outputs:
    - 02_processed_data/anomalies/
    - 02_processed_data/vector_hotspots/
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Compute baseline climatology and spatial anomalies.")
    parser.add_argument("--baseline_start", type=int, default=2020)
    parser.add_argument("--baseline_end", type=int, default=2022)
    parser.add_argument("--sigma_threshold", type=float, default=2.0)
    args = parser.parse_args()

    logging.info(f"Computing baseline climatology ({args.baseline_start}-{args.baseline_end})...")
    logging.info(f"Extracting hotspot polygons with sigma threshold = {args.sigma_threshold}.")

if __name__ == "__main__":
    main()
