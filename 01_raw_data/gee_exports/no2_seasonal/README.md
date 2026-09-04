# NO2_SEASONAL Raw Archive

**Purpose:** Seasonal Sentinel-5P TROPOMI tropospheric NO2 column composites.  
**Pipeline Role:** Used for multi-pollutant co-emission ratio analysis (dCH4/dNO2) to trace thermal combustion.  
**Input Prerequisites:** GEE Collection: COPERNICUS/S5P/OFFL/L3_NO2. qa_value >= 0.75.  
**Expected Files:** `NO2_Seasonal_India_YYYY-Season.tif (24 GeoTIFF files). Units: mol/m2.`  
**Governance Rules:** CRS: EPSG:4326. Grid resolution matches CH4 composite grid exactly.  
**Responsible Script:** [`03_scripts/01_gee_export/02_export_s5p_no2_co.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/01_gee_export/02_export_s5p_no2_co.py)
