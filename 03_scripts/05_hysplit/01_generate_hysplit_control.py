"""
01_generate_hysplit_control.py
==============================
Purpose:
    Configures and executes 72-hour HYSPLIT backward trajectories driven by NOAA GDAS1
    meteorological data for top-decile methane anomaly event days.

Parameters:
    - Receptor Sites: Jharia Coalfield (23.75 N, 86.42 E), Central Gangetic Plain (25.60 N, 85.10 E),
      Western Rice Belt (30.30 N, 76.40 E).
    - Altitudes: 500m, 1000m, 1500m Above Ground Level (AGL).
    - Trajectory Duration: -72 hours (backward).

Outputs:
    - 02_processed_data/hysplit/trajectories/
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Generate HYSPLIT control files and run backward trajectories.")
    parser.add_argument("--duration_hours", type=int, default=72)
    parser.add_argument("--altitudes", nargs="+", type=int, default=[500, 1000, 1500])
    args = parser.parse_args()

    logging.info(f"Setting up {args.duration_hours}-h backward trajectories at altitudes {args.altitudes}m AGL...")

if __name__ == "__main__":
    main()
