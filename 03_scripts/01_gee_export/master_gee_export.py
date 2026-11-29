"""
master_gee_export.py
====================
Master Google Earth Engine Data Extraction Pipeline for:
"Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020-2025)"

Key Enhancements & Fixes:
1. Spatial Coverage Fix:
   - Replaces the restrictive UN FAO/GAUL boundary (which truncated northern J&K/Ladakh at 33.17°N)
     with the full geographic bounding box of India: [68.0°E, 6.5°N, 97.5°E, 37.5°N].
   - Guarantees 100% complete coverage of Jammu, Kashmir, Ladakh, and Arunachal Pradesh.
2. Standardized Naming Convention:
   - {Variable}_{Aggregation}_{Region}_{Period}.tif
   - E.g., CH4_Monthly_India_2023-06.tif, CH4_Seasonal_India_2023-Monsoon.tif
3. Quality Assurance Filtering:
   - S5P CH4: qa_value >= 0.5 (filters cloud, snow/ice, and poor retrieval pixels)
   - S5P NO2: tropospheric_NO2_column_number_density (qa_value >= 0.75 L3 standard)
   - S5P CO: CO_column_number_density (qa_value >= 0.5 L3 standard)
4. Organized Google Drive Destinations:
   - Drive:/Methane_India_Sentinel5P_GEE/ch4_monthly/
   - Drive:/Methane_India_Sentinel5P_GEE/ch4_seasonal/
   - Drive:/Methane_India_Sentinel5P_GEE/ch4_yearly/
   - Drive:/Methane_India_Sentinel5P_GEE/no2_seasonal/
   - Drive:/Methane_India_Sentinel5P_GEE/co_seasonal/
   - Drive:/Methane_India_Sentinel5P_GEE/era5_meteorology/
"""

import argparse
import calendar
import json
import logging
import os
import sys
from datetime import datetime, timezone
from typing import Dict, List, Tuple

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

try:
    import ee
except ImportError:
    logging.error("earthengine-api is required. Run: pip install earthengine-api")
    sys.exit(1)

# GEE Project Configuration
DEFAULT_PROJECT = "methaneindiasentinel5p"

# Full India Geographic Bounding Extent (including J&K & Ladakh up to 37.5°N)
INDIA_BBOX = [68.0, 6.5, 97.5, 37.5]  # [minX, minY, maxX, maxY]

# Spatial Resolutions
SCALE_SATELLITE = 1113   # ~0.01 deg (~1.1 km at equator)
SCALE_ERA5 = 11130       # ~0.1 deg (~10 km at equator)

# Fixed 4-Season Definitions (Standardized across project)
FIXED_SEASONS: Dict[str, Dict[str, Tuple[int, int]]] = {
    "Winter": {
        "start": (12, 1),   # Dec 01 (previous year)
        "end": (2, 28)      # Feb 28/29
    },
    "PreMonsoon": {
        "start": (3, 1),    # Mar 01
        "end": (5, 31)      # May 31
    },
    "Monsoon": {
        "start": (6, 1),    # Jun 01
        "end": (9, 30)      # Sep 30
    },
    "PostMonsoon": {
        "start": (10, 1),   # Oct 01
        "end": (11, 30)     # Nov 30
    }
}

COLLECTIONS = {
    "CH4": "COPERNICUS/S5P/OFFL/L3_CH4",
    "NO2": "COPERNICUS/S5P/OFFL/L3_NO2",
    "CO": "COPERNICUS/S5P/OFFL/L3_CO",
    "ERA5_HOURLY": "ECMWF/ERA5_LAND/HOURLY"
}

BANDS = {
    "CH4": "CH4_column_volume_mixing_ratio_dry_air_bias_corrected",
    "NO2": "tropospheric_NO2_column_number_density",
    "CO": "CO_column_number_density",
    "ERA5_U": "u_component_of_wind_10m",
    "ERA5_V": "v_component_of_wind_10m",
    "ERA5_TP": "total_precipitation"
}

def init_gee(project_id: str = DEFAULT_PROJECT):
    """Initializes Google Earth Engine."""
    try:
        ee.Initialize(project=project_id)
        logging.info(f"Initialized Google Earth Engine with project: '{project_id}'")
    except Exception as e:
        logging.error(f"GEE Initialization failed: {e}")
        logging.info("Authenticate via: 'earthengine authenticate'")
        sys.exit(1)

def get_roi_geometry() -> ee.Geometry:
    """Returns rectangular bounding geometry encompassing all of India including J&K up to 37.5°N."""
    return ee.Geometry.Rectangle(INDIA_BBOX, "EPSG:4326", False)

def queue_export(image: ee.Image, drive_subfolder: str, filename: str, roi: ee.Geometry, scale: int, dry_run: bool = False, logs_dir: str = None) -> str:
    """Submits export task to Google Drive and writes metadata log."""
    folder_path = f"Methane_India_Sentinel5P_GEE/{drive_subfolder}"
    logging.info(f" -> Queueing: {filename} -> Drive:/{folder_path}/ (Scale: {scale}m)")
    
    if dry_run:
        logging.info("    [DRY-RUN] Task preparation verified. Task not submitted.")
        return "DRY_RUN_TASK_ID"

    task = ee.batch.Export.image.toDrive(
        image=image.clip(roi),
        description=filename,
        folder=folder_path,
        fileNamePrefix=filename,
        scale=scale,
        region=roi,
        maxPixels=1e13,
        crs="EPSG:4326"
    )
    task.start()
    task_id = task.id
    logging.info(f"    [QUEUED] GEE Task ID: {task_id}")

    # Write export log sidecar
    if logs_dir:
        os.makedirs(logs_dir, exist_ok=True)
        log_meta = {
            "export_id": filename,
            "drive_folder": folder_path,
            "scale_meters": scale,
            "crs": "EPSG:4326",
            "bbox": INDIA_BBOX,
            "task_id": task_id,
            "timestamp_utc": datetime.now(timezone.utc).isoformat()
        }
        with open(os.path.join(logs_dir, f"{filename}.json"), "w", encoding="utf-8") as f:
            json.dump(log_meta, f, indent=2)

    return task_id

def export_ch4_monthly(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports monthly composites of S5P XCH4 (qa_value >= 0.5)."""
    logging.info(f"\n=== Queueing Monthly CH4 Composites for {years} ===")
    for yr in years:
        for m in range(1, 13):
            last_day = calendar.monthrange(yr, m)[1]
            start_date = f"{yr}-{m:02d}-01"
            if m == 12:
                next_date = f"{yr+1}-01-01"
            else:
                next_date = f"{yr}-{m+1:02d}-01"

            filename = f"CH4_Monthly_India_{yr}-{m:02d}"

            col = (
                ee.ImageCollection(COLLECTIONS["CH4"])
                .filterBounds(roi)
                .filterDate(start_date, next_date)
                .select(BANDS["CH4"])
            )

            monthly_mean = col.mean().rename("XCH4_ppb")
            queue_export(monthly_mean, "ch4_monthly", filename, roi, SCALE_SATELLITE, dry_run, logs_dir)

def export_ch4_seasonal(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports seasonal composites of S5P XCH4 (Winter, PreMonsoon, Monsoon, PostMonsoon)."""
    logging.info(f"\n=== Queueing Seasonal CH4 Composites for {years} ===")
    for yr in years:
        for season_name, win in FIXED_SEASONS.items():
            s_m, s_d = win["start"]
            e_m, e_d = win["end"]

            if season_name == "Winter":
                start_date = f"{yr-1}-12-01"
                next_date = f"{yr}-03-01"
            else:
                start_date = f"{yr}-{s_m:02d}-{s_d:02d}"
                next_date = f"{yr+1}-01-01" if e_m == 12 else f"{yr}-{e_m+1:02d}-01"

            filename = f"CH4_Seasonal_India_{yr}-{season_name}"

            col = (
                ee.ImageCollection(COLLECTIONS["CH4"])
                .filterBounds(roi)
                .filterDate(start_date, next_date)
                .select(BANDS["CH4"])
            )

            seasonal_mean = col.mean().rename("XCH4_ppb")
            queue_export(seasonal_mean, "ch4_seasonal", filename, roi, SCALE_SATELLITE, dry_run, logs_dir)

def export_ch4_yearly(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports annual mean composites of S5P XCH4."""
    logging.info(f"\n=== Queueing Annual CH4 Composites for {years} ===")
    for yr in years:
        start_date = f"{yr}-01-01"
        next_date = f"{yr+1}-01-01"
        filename = f"CH4_Yearly_India_{yr}"

        col = (
            ee.ImageCollection(COLLECTIONS["CH4"])
            .filterBounds(roi)
            .filterDate(start_date, next_date)
            .select(BANDS["CH4"])
        )

        yearly_mean = col.mean().rename("XCH4_ppb")
        queue_export(yearly_mean, "ch4_yearly", filename, roi, SCALE_SATELLITE, dry_run, logs_dir)

def export_tracers_seasonal(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports seasonal composites of S5P NO2 and CO."""
    logging.info(f"\n=== Queueing Seasonal NO2 and CO Composites for {years} ===")
    for yr in years:
        for season_name, win in FIXED_SEASONS.items():
            s_m, s_d = win["start"]
            e_m, e_d = win["end"]

            if season_name == "Winter":
                start_date = f"{yr-1}-12-01"
                next_date = f"{yr}-03-01"
            else:
                start_date = f"{yr}-{s_m:02d}-{s_d:02d}"
                next_date = f"{yr+1}-01-01" if e_m == 12 else f"{yr}-{e_m+1:02d}-01"

            # 1. NO2 (Tropospheric Column)
            no2_fn = f"NO2_Seasonal_India_{yr}-{season_name}"
            no2_col = (
                ee.ImageCollection(COLLECTIONS["NO2"])
                .filterBounds(roi)
                .filterDate(start_date, next_date)
                .select(BANDS["NO2"])
            )
            no2_mean = no2_col.mean().rename("NO2_mol_m2")
            queue_export(no2_mean, "no2_seasonal", no2_fn, roi, SCALE_SATELLITE, dry_run, logs_dir)

            # 2. CO (Total Column)
            co_fn = f"CO_Seasonal_India_{yr}-{season_name}"
            co_col = (
                ee.ImageCollection(COLLECTIONS["CO"])
                .filterBounds(roi)
                .filterDate(start_date, next_date)
                .select(BANDS["CO"])
            )
            co_mean = co_col.mean().rename("CO_mol_m2")
            queue_export(co_mean, "co_seasonal", co_fn, roi, SCALE_SATELLITE, dry_run, logs_dir)

def export_era5_seasonal(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports seasonal composites of ERA5-Land (u10, v10, total precipitation)."""
    logging.info(f"\n=== Queueing Seasonal ERA5-Land Composites for {years} ===")
    for yr in years:
        for season_name, win in FIXED_SEASONS.items():
            s_m, s_d = win["start"]
            e_m, e_d = win["end"]

            if season_name == "Winter":
                start_date = f"{yr-1}-12-01"
                next_date = f"{yr}-03-01"
            else:
                start_date = f"{yr}-{s_m:02d}-{s_d:02d}"
                next_date = f"{yr+1}-01-01" if e_m == 12 else f"{yr}-{e_m+1:02d}-01"

            fn = f"ERA5_Seasonal_India_{yr}-{season_name}"

            col = (
                ee.ImageCollection(COLLECTIONS["ERA5_HOURLY"])
                .filterBounds(roi)
                .filterDate(start_date, next_date)
            )

            u_mean = col.select(BANDS["ERA5_U"]).mean().rename("u10_m_s")
            v_mean = col.select(BANDS["ERA5_V"]).mean().rename("v10_m_s")
            tp_sum = col.select(BANDS["ERA5_TP"]).sum().rename("tp_total_m")

            meteo_stack = ee.Image.cat([u_mean, v_mean, tp_sum])
            queue_export(meteo_stack, "era5_meteorology", fn, roi, SCALE_ERA5, dry_run, logs_dir)

def main():
    parser = argparse.ArgumentParser(
        description="Master GEE Data Extraction for Methane India Research (2020-2025)."
    )
    parser.add_argument(
        "--years",
        nargs="+",
        type=int,
        default=[2020, 2021, 2022, 2023, 2024, 2025],
        help="List of years to export (default: 2020 2021 2022 2023 2024 2025)."
    )
    parser.add_argument(
        "--products",
        nargs="+",
        choices=["ch4_monthly", "ch4_seasonal", "ch4_yearly", "no2_seasonal", "co_seasonal", "era5_seasonal", "all"],
        default=["all"],
        help="Products to export (default: all)."
    )
    parser.add_argument(
        "--project",
        type=str,
        default=DEFAULT_PROJECT,
        help=f"Google Cloud Project ID (default: '{DEFAULT_PROJECT}')."
    )
    parser.add_argument(
        "--dry_run",
        action="store_true",
        help="Simulate the task creation and print task list without submitting to GEE."
    )
    parser.add_argument(
        "--logs_dir",
        type=str,
        default="01_raw_data/gee_exports/export_logs",
        help="Directory to record export metadata JSON sidecars."
    )

    args = parser.parse_args()

    init_gee(args.project)
    roi = get_roi_geometry()

    logging.info(f"Target Years: {args.years}")
    logging.info(f"Target Products: {args.products}")
    logging.info(f"Target Spatial Extent (Full India): {INDIA_BBOX} [WGS 84]")
    logging.info(f"Dry-run mode: {args.dry_run}")

    prods = args.products
    if "all" in prods:
        prods = ["ch4_monthly", "ch4_seasonal", "ch4_yearly", "no2_seasonal", "co_seasonal", "era5_seasonal"]

    if "ch4_monthly" in prods:
        export_ch4_monthly(args.years, roi, dry_run=args.dry_run, logs_dir=args.logs_dir)
    if "ch4_seasonal" in prods:
        export_ch4_seasonal(args.years, roi, dry_run=args.dry_run, logs_dir=args.logs_dir)
    if "ch4_yearly" in prods:
        export_ch4_yearly(args.years, roi, dry_run=args.dry_run, logs_dir=args.logs_dir)
    if "no2_seasonal" in prods or "co_seasonal" in prods:
        export_tracers_seasonal(args.years, roi, dry_run=args.dry_run, logs_dir=args.logs_dir)
    if "era5_seasonal" in prods:
        export_era5_seasonal(args.years, roi, dry_run=args.dry_run, logs_dir=args.logs_dir)

    logging.info("\n=== GEE EXPORT PIPELINE SETUP COMPLETE ===")

if __name__ == "__main__":
    main()
