# RASTERS_CLIPPED Processed Archive

**Purpose:** Quality-filtered satellite and meteorological rasters clipped uniformly to the India boundary.  
**Pipeline Role:** Ensures identical spatial extents, pixel alignments, and bounding boxes across all variables.  
**Input Prerequisites:** Rasters from quality_filtered/ and boundary shapefiles from 01_raw_data/boundaries/Country/.  
**Expected Files:** `CH4_Monthly_India_YYYY-MM_Clipped.tif, NO2_Seasonal_India_YYYY-Season_Clipped.tif.`  
**Governance Rules:** Coordinate Reference System: EPSG:4326. Uniform boundary buffer: 0.05 degrees.  
**Responsible Script:** [`03_scripts/02_preprocessing/02_clip_resample_rasters.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/02_clip_resample_rasters.py)
