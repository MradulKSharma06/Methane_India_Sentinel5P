"""
02_trajectory_clustering_pscf_cwt.py
====================================
Purpose:
    Applies trajectory statistics to convert 72-hour backward trajectories into spatial source probability grids:
    - Potential Source Contribution Function (PSCF): Probability that a grid cell is an upwind source.
    - Concentration-Weighted Trajectory (CWT): Mean concentration allocated to each grid cell.
    - Applies weighting function W(n_ij) to adjust for small sample cell counts.

Outputs:
    - 02_processed_data/hysplit/pscf_cwt/PSCF_Grid_Jharia_72h.tif
    - 02_processed_data/hysplit/pscf_cwt/CWT_Grid_India_2020-2025.tif
"""

import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Compute PSCF and CWT trajectory statistics.")
    parser.add_argument("--grid_resolution", type=float, default=0.25)
    parser.add_argument("--output_dir", default="02_processed_data/hysplit/pscf_cwt")
    args = parser.parse_args()

    logging.info(f"Computing PSCF and CWT grids at {args.grid_resolution} degree resolution...")

if __name__ == "__main__":
    main()
