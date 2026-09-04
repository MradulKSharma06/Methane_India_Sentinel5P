# 01_GEE_EXPORT Module

**Purpose:** Google Earth Engine extraction routines for S5P CH4, NO2, CO and ERA5-Land.  
**Pipeline Role:** Retrieves raw satellite and climate rasters; enforces in-script quality filtering (qa_value >= 0.5).  
**Input Prerequisites:** GEE Python API, authenticated Earth Engine account, boundary asset.  
**Scripts Contained:** `01_export_s5p_ch4.py, 02_export_s5p_no2_co.py, 03_export_era5_land.py`  
**Governance Rules:** Always record JSON metadata sidecars in 01_raw_data/gee_exports/export_logs/.  
**Responsible Pipeline Stage:** Executed first during project data acquisition.
