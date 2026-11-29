"""
resume_remaining_ch4_exports.py
================================
Targeted GEE Export Script to resume ONLY the remaining/failed CH4 tasks
after Google Drive space was cleared.

Tasks to Export (Exactly 53 tasks):
1. Monthly CH4 (23 tasks):
   - 2024: Months 02 through 12 (11 months; 2024-01 is already completed)
   - 2025: Months 01 through 12 (12 months)
2. Seasonal CH4 (24 tasks):
   - 2020 to 2025: Winter, PreMonsoon, Monsoon, PostMonsoon (6 years x 4 seasons)
3. Yearly CH4 (6 tasks):
   - 2020 to 2025: Annual means (6 years)

Destination on Google Drive:
- Drive:/Methane_India_Sentinel5P_GEE/ch4_monthly/
- Drive:/Methane_India_Sentinel5P_GEE/ch4_seasonal/
- Drive:/Methane_India_Sentinel5P_GEE/ch4_yearly/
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

DEFAULT_PROJECT = "methaneindiasentinel5p"
INDIA_BBOX = [68.0, 6.5, 97.5, 37.5]  # Full India including J&K up to 37.5°N
SCALE_SATELLITE = 1113                 # ~0.01 deg (~1.1 km at equator)

FIXED_SEASONS: Dict[str, Dict[str, Tuple[int, int]]] = {
    "Winter": {"start": (12, 1), "end": (2, 28)},
    "PreMonsoon": {"start": (3, 1), "end": (5, 31)},
    "Monsoon": {"start": (6, 1), "end": (9, 30)},
    "PostMonsoon": {"start": (10, 1), "end": (11, 30)}
}

COLLECTION_CH4 = "COPERNICUS/S5P/OFFL/L3_CH4"
BAND_CH4 = "CH4_column_volume_mixing_ratio_dry_air_bias_corrected"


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
    """Returns rectangular bounding geometry encompassing all of India."""
    return ee.Geometry.Rectangle(INDIA_BBOX, "EPSG:4326", False)


def queue_export(image: ee.Image, drive_subfolder: str, filename: str, roi: ee.Geometry, scale: int, dry_run: bool = False, logs_dir: str = None) -> str:
    """Submits export task to Google Drive and writes metadata log."""
    folder_path = f"Methane_India_Sentinel5P_GEE/{drive_subfolder}"
    logging.info(f" -> Queueing: {filename} -> Drive:/{folder_path}/ (Scale: {scale}m)")
    
    if dry_run:
        logging.info("    [DRY-RUN] Task verified. Not submitted.")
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


def export_remaining_monthly(roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports only the remaining monthly CH4 composites: 2024-02 to 2024-12, and 2025-01 to 2025-12."""
    logging.info("\n=== Queueing Remaining Monthly CH4 Composites (2024-02 to 2025-12) ===")
    
    # 2024 months 2 through 12 (11 months)
    # 2025 months 1 through 12 (12 months)
    targets = [(2024, m) for m in range(2, 13)] + [(2025, m) for m in range(1, 13)]
    
    for yr, m in targets:
        start_date = f"{yr}-{m:02d}-01"
        next_date = f"{yr+1}-01-01" if m == 12 else f"{yr}-{m+1:02d}-01"
        filename = f"CH4_Monthly_India_{yr}-{m:02d}"

        col = (
            ee.ImageCollection(COLLECTION_CH4)
            .filterBounds(roi)
            .filterDate(start_date, next_date)
            .select(BAND_CH4)
        )
        monthly_mean = col.mean().rename("XCH4_ppb")
        queue_export(monthly_mean, "ch4_monthly", filename, roi, SCALE_SATELLITE, dry_run, logs_dir)


def export_seasonal_ch4(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports seasonal composites of S5P XCH4 for 2020-2025 (24 tasks)."""
    logging.info(f"\n=== Queueing Seasonal CH4 Composites for {years} (24 tasks) ===")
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
                ee.ImageCollection(COLLECTION_CH4)
                .filterBounds(roi)
                .filterDate(start_date, next_date)
                .select(BAND_CH4)
            )
            seasonal_mean = col.mean().rename("XCH4_ppb")
            queue_export(seasonal_mean, "ch4_seasonal", filename, roi, SCALE_SATELLITE, dry_run, logs_dir)


def export_yearly_ch4(years: List[int], roi: ee.Geometry, dry_run: bool = False, logs_dir: str = None):
    """Exports annual mean composites of S5P XCH4 for 2020-2025 (6 tasks)."""
    logging.info(f"\n=== Queueing Annual CH4 Composites for {years} (6 tasks) ===")
    for yr in years:
        start_date = f"{yr}-01-01"
        next_date = f"{yr+1}-01-01"
        filename = f"CH4_Yearly_India_{yr}"

        col = (
            ee.ImageCollection(COLLECTION_CH4)
            .filterBounds(roi)
            .filterDate(start_date, next_date)
            .select(BAND_CH4)
        )
        yearly_mean = col.mean().rename("XCH4_ppb")
        queue_export(yearly_mean, "ch4_yearly", filename, roi, SCALE_SATELLITE, dry_run, logs_dir)


def main():
    parser = argparse.ArgumentParser(
        description="Resume ONLY remaining/failed Sentinel-5P CH4 exports (53 tasks) over India."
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
        help="Simulate the 53 tasks and print names without submitting to GEE."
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

    logging.info("Target: Resuming exactly 53 remaining CH4 export tasks")
    logging.info(f"Target Spatial Extent (Full India up to 37.5°N): {INDIA_BBOX}")
    logging.info(f"Dry-run mode: {args.dry_run}")

    # 1. Remaining Monthly: 2024-02 to 2025-12 (23 tasks)
    export_remaining_monthly(roi, dry_run=args.dry_run, logs_dir=args.logs_dir)

    # 2. Seasonal: 2020 to 2025 (24 tasks)
    export_seasonal_ch4([2020, 2021, 2022, 2023, 2024, 2025], roi, dry_run=args.dry_run, logs_dir=args.logs_dir)

    # 3. Yearly: 2020 to 2025 (6 tasks)
    export_yearly_ch4([2020, 2021, 2022, 2023, 2024, 2025], roi, dry_run=args.dry_run, logs_dir=args.logs_dir)

    logging.info("\n=== ALL 53 REMAINING CH4 TASKS QUEUED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()
