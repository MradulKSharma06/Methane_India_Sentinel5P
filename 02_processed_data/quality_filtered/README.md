# QUALITY_FILTERED Processed Archive

**Purpose:** Verified rasters confirming qa_value >= 0.5 filtering and standardized nodata sentinels.  
**Pipeline Role:** Eliminates corrupt or cloud-contaminated pixels prior to geometric clipping and spatial analysis.  
**Input Prerequisites:** Raw GEE GeoTIFF exports from 01_raw_data/gee_exports/.  
**Expected Files:** `CH4_Monthly_India_YYYY-MM_QAfiltered.tif, CH4_Seasonal_India_YYYY-Season_QAfiltered.tif.`  
**Governance Rules:** Nodata must be strictly set to -9999.0 across all bands. Pixel value range must be [1600, 2200] ppb.  
**Responsible Script:** [`03_scripts/02_preprocessing/01_qa_qc_raster_check.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/01_qa_qc_raster_check.py)
