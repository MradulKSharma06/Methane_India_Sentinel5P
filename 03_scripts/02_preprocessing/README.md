# 02_PREPROCESSING Module

**Purpose:** Raster ingestion, quality verification, administrative clipping, anomaly computation, and zonal extraction.  
**Pipeline Role:** Transforms raw GEE exports into harmonized, clipped, analysis-ready rasters and zonal tables.  
**Input Prerequisites:** Raw rasters from 01_raw_data/gee_exports/ and boundaries from 01_raw_data/boundaries/.  
**Scripts Contained:** `01_qa_qc_raster_check.py, 02_clip_resample_rasters.py, 03_compute_ch4_anomalies.py, 04_extract_zonal_timeseries.py`  
**Governance Rules:** Ensure EPSG:4326, consistent nodata (-9999.0), and 2020-2022 baseline anomaly definition.  
**Responsible Pipeline Stage:** Executed second in pipeline.
