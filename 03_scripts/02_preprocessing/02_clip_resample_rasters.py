"""
02_clip_resample_rasters.py
===========================
Purpose:
    Production pipeline script for Stage 2 spatial preprocessing across all 174
    raw satellite and meteorological GeoTIFF rasters from Google Earth Engine.
    
    Adheres strictly to the Stage 2 Pre-Flight & Implementation Specification:
    1. Clips strictly to Survey of India boundary (india-soi.geojson) reaching 37.08°N.
    2. Enforces explicit polygon masking (nodata=-9999.0, filled=True) preventing corner halos.
    3. Standardizes all layers onto the single certified 0.01° target grid (3034 rows x 2925 cols).
    4. Bilinearly resamples ERA5-Land meteorology from 0.10° to 0.01° reference grid.
    5. Implements rigorous physical parameter bounds masking:
       - XCH4: [1600.0, 2400.0] ppb
       - NO2:  (1e-7, 0.001] mol/m^2
       - CO:   (1e-4, 0.10] mol/m^2
       - u10, v10: [-50.0, 50.0] m/s
       - tp:   [0.0, 10.0] m
    6. Emits per-file sidecar metadata JSON in processing_logs/.
    7. Catches and logs exceptions to stage2_failures.log without halting the pipeline.
    8. Mirrors all outputs to secondary workspace.

Usage:
    python 03_scripts/02_preprocessing/02_clip_resample_rasters.py --test_sample_only
    python 03_scripts/02_preprocessing/02_clip_resample_rasters.py
"""

import os
import sys
import glob
import json
import logging
import argparse
import datetime
import shutil
import traceback
import numpy as np
import rasterio
import rasterio.mask
from rasterio.enums import Resampling
from rasterio.warp import reproject

TARGET_SHAPE = (3034, 2925)
RAW_SATELLITE_SHAPE = (3101, 2951)  # Expected raw GEE export shape for CH4/NO2/CO
RAW_ERA5_SHAPE = (311, 296)         # Expected raw GEE export shape for ERA5
TARGET_RES = 0.009998249112250274
NODATA_VAL = -9999.0

THRESHOLDS = {
    "ch4": (1600.0, 2400.0),      # ppb
    "no2": (1e-7, 0.001),         # mol/m^2
    "co":  (1e-4, 0.10),          # mol/m^2
    "u10": (-50.0, 50.0),         # m/s
    "v10": (-50.0, 50.0),         # m/s
    "tp":  (0.0, 10.0)            # m
}

def setup_logging(log_dir: str):
    os.makedirs(log_dir, exist_ok=True)
    fail_log = os.path.join(log_dir, "stage2_failures.log")
    
    logger = logging.getLogger("stage2")
    logger.setLevel(logging.INFO)
    logger.handlers = []  # clear handlers
    
    c_handler = logging.StreamHandler(sys.stdout)
    c_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(c_handler)
    
    f_handler = logging.FileHandler(fail_log, mode="a", encoding="utf-8")
    f_handler.setLevel(logging.WARNING)
    f_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))
    logger.addHandler(f_handler)
    
    return logger, fail_log

def load_soi_geometry(geojson_path: str, logger):
    if not os.path.exists(geojson_path):
        raise FileNotFoundError(f"SOI boundary GeoJSON not found at: {geojson_path}")
    with open(geojson_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    shapes = [feat["geometry"] for feat in data["features"]]
    logger.info(f"Loaded {len(shapes)} geometry feature(s) from {geojson_path}")
    return shapes

def write_sidecar_log(log_path: str, meta_dict: dict):
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(meta_dict, f, indent=2)

def process_satellite_file(src_path: str, dst_path: str, shapes: list, var_type: str, ref_shape: tuple, ref_transform, logger) -> dict:
    with rasterio.open(src_path) as src:
        out_image, out_transform = rasterio.mask.mask(
            src, shapes, crop=True, nodata=NODATA_VAL, filled=True
        )
        data = out_image[0].astype(np.float32)
        
        # Verify alignment to reference grid
        assert data.shape == ref_shape, f"Shape mismatch in {src_path}: {data.shape} vs {ref_shape}"
        for idx in range(6):
            assert abs(out_transform[idx] - ref_transform[idx]) < 1e-6, f"Transform mismatch at index {idx} in {src_path}"
            
        low, high = THRESHOLDS[var_type]
        invalid_mask = (data < low) | (data > high) | np.isnan(data)
        data[invalid_mask] = NODATA_VAL
        
        valid_mask = (data != NODATA_VAL)
        valid_count = int(np.sum(valid_mask))
        
        b_min = float(np.min(data[valid_mask])) if valid_count > 0 else None
        b_max = float(np.max(data[valid_mask])) if valid_count > 0 else None
        b_mean = float(np.mean(data[valid_mask])) if valid_count > 0 else None
        
        profile = src.profile.copy()
        profile.update({
            "height": data.shape[0],
            "width": data.shape[1],
            "transform": out_transform,
            "nodata": NODATA_VAL,
            "dtype": rasterio.float32,
            "compress": "lzw",
            "predictor": 2,
            "tiled": True,
            "blockxsize": 256,
            "blockysize": 256,
            "count": 1
        })
        
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        with rasterio.open(dst_path, "w", **profile) as dst:
            dst.write(data, 1)
            
        meta_log = {
            "input_path": src_path,
            "output_path": dst_path,
            "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "crs": str(src.crs),
            "shape": list(data.shape),
            "transform": [out_transform[i] for i in range(6)],
            "nodata": NODATA_VAL,
            "band_count": 1,
            "variable": var_type,
            "valid_pixel_count": valid_count,
            "min": b_min,
            "max": b_max,
            "mean": b_mean
        }
        return meta_log

def process_era5_file(src_path: str, dst_path: str, ref_transform, ref_shape: tuple, land_mask: np.ndarray, logger) -> dict:
    with rasterio.open(src_path) as src:
        dest_data = np.full((src.count, ref_shape[0], ref_shape[1]), NODATA_VAL, dtype=np.float32)
        
        # Resolve source nodata: use file metadata if present, else None
        # (ERA5 GEE exports have nodata=None; passing None is safe and
        # prevents reproject from treating any sentinel as valid)
        era5_src_nodata = src.nodata
        
        for b_idx in range(1, src.count + 1):
            reproject(
                source=rasterio.band(src, b_idx),
                destination=dest_data[b_idx - 1],
                src_transform=src.transform,
                src_crs=src.crs,
                dst_transform=ref_transform,
                dst_crs='EPSG:4326',
                resampling=Resampling.bilinear,
                src_nodata=era5_src_nodata,
                dst_nodata=NODATA_VAL
            )
            
        for b in range(src.count):
            dest_data[b][land_mask] = NODATA_VAL
            
        u10 = dest_data[0]
        v10 = dest_data[1]
        tp  = dest_data[2]
        
        u10[(u10 < THRESHOLDS["u10"][0]) | (u10 > THRESHOLDS["u10"][1]) | np.isnan(u10)] = NODATA_VAL
        v10[(v10 < THRESHOLDS["v10"][0]) | (v10 > THRESHOLDS["v10"][1]) | np.isnan(v10)] = NODATA_VAL
        tp[(tp < THRESHOLDS["tp"][0]) | (tp > THRESHOLDS["tp"][1]) | np.isnan(tp)] = NODATA_VAL
        
        profile = {
            "driver": "GTiff",
            "height": ref_shape[0],
            "width": ref_shape[1],
            "count": 3,
            "dtype": rasterio.float32,
            "crs": 'EPSG:4326',
            "transform": ref_transform,
            "nodata": NODATA_VAL,
            "compress": "lzw",
            "predictor": 2,
            "tiled": True,
            "blockxsize": 256,
            "blockysize": 256
        }
        
        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
        with rasterio.open(dst_path, "w", **profile) as dst:
            dst.write(u10, 1)
            dst.write(v10, 2)
            dst.write(tp, 3)
            dst.set_band_description(1, "u10_m_s")
            dst.set_band_description(2, "v10_m_s")
            dst.set_band_description(3, "tp_total_m")
            
        valid_u10 = (u10 != NODATA_VAL)
        valid_v10 = (v10 != NODATA_VAL)
        valid_tp  = (tp  != NODATA_VAL)
        valid_all = valid_u10 & valid_v10 & valid_tp
        valid_count = int(np.sum(valid_all))
        
        meta_log = {
            "input_path": src_path,
            "output_path": dst_path,
            "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "crs": "EPSG:4326",
            "shape": list(ref_shape),
            "transform": [ref_transform[i] for i in range(6)],
            "nodata": NODATA_VAL,
            "band_count": 3,
            "variable": "era5_meteorology",
            "valid_pixel_count": valid_count,
            "valid_pixel_count_u10": int(np.sum(valid_u10)),
            "valid_pixel_count_v10": int(np.sum(valid_v10)),
            "valid_pixel_count_tp":  int(np.sum(valid_tp)),
            "mean_u10": float(np.mean(u10[valid_u10])) if np.any(valid_u10) else None,
            "mean_v10": float(np.mean(v10[valid_v10])) if np.any(valid_v10) else None,
            "mean_tp_m": float(np.mean(tp[valid_tp])) if np.any(valid_tp) else None,
            "min_tp_m": float(np.min(tp[valid_tp])) if np.any(valid_tp) else None,
            "max_tp_m": float(np.max(tp[valid_tp])) if np.any(valid_tp) else None
        }
        return meta_log

def run_stage2(boundary_path: str, input_dir: str, output_dir: str, mirror_dir: str = None, test_sample_only: bool = False):
    logs_dir = os.path.join(output_dir, "processing_logs")
    logger, fail_log_path = setup_logging(logs_dir)
    
    logger.info("================================================================================")
    logger.info("STARTING STAGE 2 PREPROCESSING (CLIP + RESAMPLE + BOUNDS MASKING)")
    logger.info(f"Mode: {'TEST SAMPLE ONLY (6 files)' if test_sample_only else 'FULL BATCH (174 files)'}")
    logger.info("================================================================================")
    
    shapes = load_soi_geometry(boundary_path, logger)
    
    # Establish single reference grid from CH4 Yearly 2024
    ref_path = os.path.join(input_dir, "ch4_yearly", "CH4_Yearly_India_2024.tif")
    if not os.path.exists(ref_path):
        ref_path = glob.glob(os.path.join(input_dir, "ch4_monthly", "*.tif"))[0]
        
    logger.info(f"Deriving single reference target grid from: {ref_path}")
    with rasterio.open(ref_path) as ref_src:
        ref_img, ref_transform = rasterio.mask.mask(
            ref_src, shapes, crop=True, nodata=NODATA_VAL, filled=True
        )
        ref_shape = ref_img[0].shape
        land_outside_mask = (ref_img[0] == NODATA_VAL)
        
    logger.info(f"Certified Target Grid Shape: {ref_shape} | Expected: {TARGET_SHAPE}")
    assert ref_shape == TARGET_SHAPE, f"Shape mismatch: {ref_shape} vs {TARGET_SHAPE}"
    
    collections = [
        ("ch4_monthly", "ch4"),
        ("ch4_seasonal", "ch4"),
        ("ch4_yearly", "ch4"),
        ("no2_seasonal", "no2"),
        ("co_seasonal", "co")
    ]
    
    # ──────────────────────────────────────────────────────────────────────────
    # PRE-BATCH GRID VERIFICATION: confirm every raw input matches expected grid
    # before processing, so misaligned files are caught early, not mid-batch.
    # ──────────────────────────────────────────────────────────────────────────
    logger.info("\n--- Pre-batch grid verification ---")
    grid_mismatches = []
    
    for sub, _ in collections:
        for fpath in sorted(glob.glob(os.path.join(input_dir, sub, "*.tif"))):
            with rasterio.open(fpath) as s:
                if s.shape != RAW_SATELLITE_SHAPE:
                    grid_mismatches.append((fpath, s.shape, RAW_SATELLITE_SHAPE))
                if str(s.crs) != "EPSG:4326":
                    grid_mismatches.append((fpath, f"CRS={s.crs}", "Expected EPSG:4326"))
    
    for fpath in sorted(glob.glob(os.path.join(input_dir, "era5_meteorology", "*.tif"))):
        with rasterio.open(fpath) as s:
            if s.shape != RAW_ERA5_SHAPE:
                grid_mismatches.append((fpath, s.shape, RAW_ERA5_SHAPE))
            if str(s.crs) != "EPSG:4326":
                grid_mismatches.append((fpath, f"CRS={s.crs}", "Expected EPSG:4326"))
    
    if grid_mismatches:
        for fpath, actual, expected in grid_mismatches:
            logger.warning(f"GRID MISMATCH: {os.path.basename(fpath)} — got {actual}, expected {expected}")
        raise RuntimeError(
            f"Pre-batch verification FAILED: {len(grid_mismatches)} file(s) have unexpected grid. "
            f"Fix inputs before running. See warnings above."
        )
    else:
        logger.info("All raw input files passed grid verification (shape + CRS).")
    
    total_processed = 0
    total_failed = 0
    failures = []
    
    # If test sample only, select 1 representative file per collection
    for sub, var_type in collections:
        all_files = sorted(glob.glob(os.path.join(input_dir, sub, "*.tif")))
        target_files = [all_files[0]] if test_sample_only else all_files
        
        logger.info(f"\nProcessing '{sub}' ({len(target_files)} file(s))...")
        for src_p in target_files:
            fn = os.path.basename(src_p)
            dst_p = os.path.join(output_dir, sub, fn)
            log_p = os.path.join(logs_dir, f"{os.path.splitext(fn)[0]}.json")
            
            try:
                stats = process_satellite_file(src_p, dst_p, shapes, var_type, ref_shape, ref_transform, logger)
                write_sidecar_log(log_p, stats)
                
                if mirror_dir:
                    m_dst = os.path.join(mirror_dir, sub, fn)
                    os.makedirs(os.path.dirname(m_dst), exist_ok=True)
                    shutil.copy2(dst_p, m_dst)
                    
                total_processed += 1
                logger.info(f" [OK] {fn:38s} | Valid: {stats['valid_pixel_count']:7d} | Mean: {stats['mean']:.4e}")
            except Exception as e:
                total_failed += 1
                tb = traceback.format_exc()
                failures.append((src_p, type(e).__name__, str(e)))
                logger.error(f" [FAIL] {fn}: {type(e).__name__}: {e}")
                logger.warning(f"TRACEBACK for {fn}:\n{tb}")
                
    # Process ERA5
    all_era5 = sorted(glob.glob(os.path.join(input_dir, "era5_meteorology", "*.tif")))
    target_era5 = [all_era5[0]] if test_sample_only else all_era5
    
    logger.info(f"\nProcessing 'era5_meteorology' ({len(target_era5)} file(s))...")
    for src_p in target_era5:
        fn = os.path.basename(src_p)
        dst_p = os.path.join(output_dir, "era5_meteorology", fn)
        log_p = os.path.join(logs_dir, f"{os.path.splitext(fn)[0]}.json")
        
        try:
            stats = process_era5_file(src_p, dst_p, ref_transform, ref_shape, land_outside_mask, logger)
            write_sidecar_log(log_p, stats)
            
            if mirror_dir:
                m_dst = os.path.join(mirror_dir, "era5_meteorology", fn)
                os.makedirs(os.path.dirname(m_dst), exist_ok=True)
                shutil.copy2(dst_p, m_dst)
                
            total_processed += 1
            logger.info(f" [OK] {fn:38s} | Valid: {stats['valid_pixel_count']:7d} | u10: {stats['mean_u10']:+.2f} m/s | tp: {stats['mean_tp_m']*1000:6.1f} mm")
        except Exception as e:
            total_failed += 1
            tb = traceback.format_exc()
            failures.append((src_p, type(e).__name__, str(e)))
            logger.error(f" [FAIL] {fn}: {type(e).__name__}: {e}")
            logger.warning(f"TRACEBACK for {fn}:\n{tb}")
            
    total_expected = total_processed + total_failed
    logger.info("\n================================================================================")
    logger.info(f"STAGE 2 BATCH SUMMARY: {total_processed} / {total_expected} Succeeded. {total_failed} Failed.")
    if total_failed > 0:
        logger.warning(f"Failures recorded in: {fail_log_path}")
        for fp, exc_type, exc_msg in failures:
            logger.warning(f" - {fp}: [{exc_type}] {exc_msg}")
    logger.info("================================================================================")

def main():
    parser = argparse.ArgumentParser(description="Stage 2 Batch Clip, Resample, and Masking.")
    parser.add_argument("--boundary_geojson", default="01_raw_data/boundaries/Country/india-soi.geojson")
    parser.add_argument("--input_dir", default="01_raw_data/gee_exports")
    parser.add_argument("--output_dir", default="02_processed_data/rasters_clipped")
    parser.add_argument("--mirror_dir", default="d:/Projects/Methane_India_Sentinel5P/02_processed_data/rasters_clipped")
    parser.add_argument("--test_sample_only", action="store_true", help="Process only 1 file per collection (6 files total) for pre-flight testing.")
    args = parser.parse_args()

    run_stage2(args.boundary_geojson, args.input_dir, args.output_dir, args.mirror_dir, args.test_sample_only)

if __name__ == "__main__":
    main()
