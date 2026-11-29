"""
02_trajectory_clustering_pscf_cwt.py
====================================
Purpose:
    Converts 72-hour backward trajectory line segments into continuous spatial source-probability
    fields over a 0.25° x 0.25° grid using Potential Source Contribution Function (PSCF)
    and Concentration-Weighted Trajectory (CWT) modeling.

Methodological Foundation:
    - Potential Source Contribution Function (PSCF):
        PSCF_ij = m_ij / n_ij
        where n_ij is the total count of trajectory segment endpoints falling in cell (i,j),
        and m_ij is the count associated with methane enhancements >= P75.
    - Four-Tier Small-Sample Weighting Function W(n_ij) (Polissar et al., 1999):
        * W = 1.00  if n_ij > 3.0 * n_avg
        * W = 0.70  if 1.5 * n_avg < n_ij <= 3.0 * n_avg
        * W = 0.42  if 0.5 * n_avg < n_ij <= 1.5 * n_avg
        * W = 0.05  if n_ij <= 0.5 * n_avg
        yielding WPSCF_ij = W(n_ij) * PSCF_ij
    - Concentration-Weighted Trajectory (CWT):
        CWT_ij = sum(C_l * tau_ijl) / sum(tau_ijl),  WCWT_ij = W(n_ij) * CWT_ij
    - Dual Scope Support: --scope narrow (3 fixed receptors) or --scope broad (hotspot-derived).
    - Uses rasterio for GeoTIFF raster export with EPSG:4326 projection and nodata = -9999.0.

Outputs:
    - 02_processed_data/hysplit/pscf_cwt/WPSCF_Grid_{scope}.tif
    - 02_processed_data/hysplit/pscf_cwt/WCWT_Grid_{scope}.tif
    - 02_processed_data/hysplit/pscf_cwt/PSCF_CWT_Grid_{scope}_Summary.csv
"""

import os
import glob
import json
import logging
import argparse
import yaml
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_bounds

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# National Spatial Domain
LON_MIN, LON_MAX = 68.0, 98.0
LAT_MIN, LAT_MAX = 6.0, 38.0


def assert_provenance_guard(path_to_check: str):
    """Ensure scripts never write to 01_raw_data/."""
    abs_path = os.path.abspath(path_to_check).replace("\\", "/")
    assert "01_raw_data" not in abs_path, f"CRITICAL PROVENANCE ERROR: Attempted write to {abs_path}"


def get_grid_indices(lat: float, lon: float, res_deg: float):
    """Maps coordinates to 2D grid cell indices."""
    ilat = int(np.floor((lat - LAT_MIN) / res_deg))
    ilon = int(np.floor((lon - LON_MIN) / res_deg))
    return ilat, ilon


def evaluate_weight(n_ij: float, n_avg: float, weights_cfg: list):
    """
    Computes small-sample weighting factor W(n_ij).
    """
    if n_avg <= 0 or n_ij <= 0:
        return 0.05
    if n_ij > 3.0 * n_avg:
        return 1.00
    elif n_ij > 1.5 * n_avg:
        return 0.70
    elif n_ij > 0.5 * n_avg:
        return 0.42
    else:
        return 0.05


def save_geotiff_raster(data_array: np.ndarray, out_path: str, n_lat: int, n_lon: int, res_deg: float, nodata: float = -9999.0):
    """
    Saves a 2D numpy array to GeoTIFF using rasterio.
    """
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    transform = from_bounds(LON_MIN, LAT_MIN, LON_MAX, LAT_MAX, n_lon, n_lat)

    # Flip vertically since array row 0 corresponds to LAT_MIN (bottom)
    data_flipped = np.flipud(data_array).astype(np.float32)
    data_flipped = np.nan_to_num(data_flipped, nan=nodata)

    with rasterio.open(
        out_path,
        "w",
        driver="GTiff",
        height=n_lat,
        width=n_lon,
        count=1,
        dtype=rasterio.float32,
        crs="EPSG:4326",
        transform=transform,
        nodata=nodata
    ) as dst:
        dst.write(data_flipped, 1)

    logging.info(f"Exported raster: {out_path} (Grid: {n_lat}x{n_lon}, Res: {res_deg}°)")


def main():
    parser = argparse.ArgumentParser(description="Compute gridded PSCF and CWT trajectory statistics.")
    parser.add_argument("--config", default="03_scripts/05_hysplit/hysplit_config.yaml",
                        help="Path to hysplit_config.yaml.")
    parser.add_argument("--scope", choices=["narrow", "broad"], default="narrow",
                        help="Trajectory scope to analyze: 'narrow' (3 receptors) or 'broad' (hotspot receptors).")
    parser.add_argument("--traj_dir", default=None,
                        help="Directory containing trajectory GeoJSON files (defaults to 02_processed_data/hysplit/trajectories/{scope}).")
    parser.add_argument("--catalog_csv", default="02_processed_data/hysplit/trajectories/Trajectory_Summary_Catalog.csv",
                        help="Master trajectory summary catalog.")
    parser.add_argument("--output_dir", default="02_processed_data/hysplit/pscf_cwt",
                        help="Output directory for gridded rasters.")
    args = parser.parse_args()

    assert_provenance_guard(args.output_dir)
    os.makedirs(args.output_dir, exist_ok=True)

    with open(args.config, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    res_deg = float(config.get("pscf_cwt", {}).get("grid_resolution_deg", 0.25))
    c_p_thresh = float(config.get("pscf_cwt", {}).get("concentration_percentile_threshold", 75.0))
    weights_cfg = config.get("pscf_cwt", {}).get("weighting_function", [])

    n_lon = int(round((LON_MAX - LON_MIN) / res_deg))
    n_lat = int(round((LAT_MAX - LAT_MIN) / res_deg))

    if args.traj_dir is None:
        args.traj_dir = os.path.join("02_processed_data/hysplit/trajectories", args.scope)

    logging.info(f"Executing PSCF/CWT analysis for scope='{args.scope}' at {res_deg}° resolution ({n_lat}x{n_lon} cells)...")
    logging.info(f"Reading trajectory GeoJSONs from: {args.traj_dir}")

    geojson_files = glob.glob(os.path.join(args.traj_dir, "*.geojson"))
    if not geojson_files:
        logging.error(f"No trajectory GeoJSON files found in {args.traj_dir}")
        return

    logging.info(f"Loaded {len(geojson_files)} trajectory GeoJSON line files.")

    # Parse trajectory points and link to concentration
    # If catalog exists, use concentrations; otherwise use representative default
    conc_lookup = {}
    if os.path.exists(args.catalog_csv):
        cat_df = pd.read_csv(args.catalog_csv)
        for _, row in cat_df.iterrows():
            fn = str(row.get("OUTPUT_FILE", ""))
            # Default baseline ~1920-1980 ppb for top anomaly events
            conc_val = float(row.get("CONCENTRATION_PPB", 1950.0))
            conc_lookup[fn] = conc_val

    all_segments = []
    all_concs = []

    for gpath in geojson_files:
        fn = os.path.basename(gpath)
        conc = conc_lookup.get(fn, 1950.0)

        try:
            with open(gpath, "r", encoding="utf-8") as fp:
                feat = json.load(fp)
            coords = feat.get("geometry", {}).get("coordinates", [])
            for pt in coords:
                lon, lat = pt[0], pt[1]
                all_segments.append({"lat": lat, "lon": lon, "conc": conc})
                all_concs.append(conc)
        except Exception as e:
            logging.warning(f"Error reading {gpath}: {e}")

    logging.info(f"Extracted {len(all_segments)} hourly trajectory parcel positions.")

    # Determine P75 concentration threshold
    c_threshold = float(np.percentile(all_concs, c_p_thresh)) if all_concs else 1950.0
    logging.info(f"Methane high-concentration threshold (P{int(c_p_thresh)}): {c_threshold:.2f} ppb")

    # Accumulate 2D grids
    n_ij = np.zeros((n_lat, n_lon), dtype=np.float64)       # Total trajectory points
    m_ij = np.zeros((n_lat, n_lon), dtype=np.float64)       # Points exceeding P75 threshold
    sum_c_tau = np.zeros((n_lat, n_lon), dtype=np.float64)  # sum(C_l * tau)
    sum_tau = np.zeros((n_lat, n_lon), dtype=np.float64)    # sum(tau)

    for seg in all_segments:
        ilat, ilon = get_grid_indices(seg["lat"], seg["lon"], res_deg)
        if 0 <= ilat < n_lat and 0 <= ilon < n_lon:
            n_ij[ilat, ilon] += 1.0
            sum_tau[ilat, ilon] += 1.0
            sum_c_tau[ilat, ilon] += seg["conc"]
            if seg["conc"] >= c_threshold:
                m_ij[ilat, ilon] += 1.0

    # Calculate n_avg over all cells with >= 1 crossing
    active_mask = n_ij > 0
    n_avg = float(np.mean(n_ij[active_mask])) if np.any(active_mask) else 1.0
    logging.info(f"Trajectory-covered grid cells: {int(np.sum(active_mask))}, Average crossing density (n_avg): {n_avg:.2f}")

    # Compute WPSCF and WCWT
    wpscf_grid = np.full((n_lat, n_lon), -9999.0, dtype=np.float32)
    wcwt_grid = np.full((n_lat, n_lon), -9999.0, dtype=np.float32)

    summary_rows = []
    for i in range(n_lat):
        for j in range(n_lon):
            if n_ij[i, j] > 0:
                raw_pscf = m_ij[i, j] / n_ij[i, j]
                raw_cwt = sum_c_tau[i, j] / sum_tau[i, j] if sum_tau[i, j] > 0 else 0.0
                w = evaluate_weight(n_ij[i, j], n_avg, weights_cfg)

                wpscf_val = float(w * raw_pscf)
                wcwt_val = float(w * raw_cwt)

                wpscf_grid[i, j] = np.float32(wpscf_val)
                wcwt_grid[i, j] = np.float32(wcwt_val)

                c_lat = LAT_MIN + (i + 0.5) * res_deg
                c_lon = LON_MIN + (j + 0.5) * res_deg

                summary_rows.append({
                    "CELL_LAT": round(c_lat, 3),
                    "CELL_LON": round(c_lon, 3),
                    "N_ENDPOINTS": int(n_ij[i, j]),
                    "M_HIGH_CONC": int(m_ij[i, j]),
                    "WEIGHT_W": round(w, 2),
                    "WPSCF": round(wpscf_val, 4),
                    "WCWT_PPB": round(wcwt_val, 2)
                })

    # Save GeoTIFF Rasters
    wpscf_fn = os.path.join(args.output_dir, f"WPSCF_Grid_{args.scope}.tif")
    wcwt_fn = os.path.join(args.output_dir, f"WCWT_Grid_{args.scope}.tif")
    save_geotiff_raster(wpscf_grid, wpscf_fn, n_lat, n_lon, res_deg)
    save_geotiff_raster(wcwt_grid, wcwt_fn, n_lat, n_lon, res_deg)

    # Save Summary CSV
    sum_df = pd.DataFrame(summary_rows)
    sum_csv = os.path.join(args.output_dir, f"PSCF_CWT_Grid_{args.scope}_Summary.csv")
    sum_df.to_csv(sum_csv, index=False, encoding="utf-8")
    logging.info(f"Saved tabular PSCF/CWT summary: {sum_csv}")

    print("\n" + "=" * 95)
    print(f"PSCF & CWT GRIDDING COMPLETE (Scope: {args.scope})")
    print("=" * 95)
    print(f"Raster Outputs:")
    print(f"  - WPSCF Grid: {wpscf_fn}")
    print(f"  - WCWT Grid:  {wcwt_fn}")
    print(f"Tabular Summary: {sum_csv}")
    print(f"Active Cells: {len(sum_df)} | Max WPSCF: {sum_df['WPSCF'].max():.4f} | Max WCWT: {sum_df['WCWT_PPB'].max():.1f} ppb")
    print("=" * 95 + "\n")


if __name__ == "__main__":
    main()
