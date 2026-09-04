# CO_SEASONAL Raw Archive

**Purpose:** Seasonal Sentinel-5P TROPOMI total column CO composites.  
**Pipeline Role:** Used for pyrogenic vs. biogenic source separation (dCH4/dCO ratio mapping).  
**Input Prerequisites:** GEE Collection: COPERNICUS/S5P/OFFL/L3_CO. qa_value >= 0.5.  
**Expected Files:** `CO_Seasonal_India_YYYY-Season.tif (24 GeoTIFF files). Units: mol/m2.`  
**Governance Rules:** CRS: EPSG:4326. Resampled to 0.01 deg grid.  
**Responsible Script:** [`03_scripts/01_gee_export/02_export_s5p_no2_co.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/01_gee_export/02_export_s5p_no2_co.py)
