# CH4_MONTHLY Raw Archive

**Purpose:** Monthly Sentinel-5P TROPOMI XCH4 composites across India (2020-01 to 2025-12).  
**Pipeline Role:** Fed into zonal district extraction, monthly trend regressions, and seasonal gap analysis.  
**Input Prerequisites:** GEE Collection: COPERNICUS/S5P/OFFL/L3_CH4. qa_value >= 0.5 applied pre-composite.  
**Expected Files:** `CH4_Monthly_India_YYYY-MM.tif (72 GeoTIFF files covering 2020-01 to 2025-12).`  
**Governance Rules:** File naming: CH4_Monthly_India_YYYY-MM.tif. EPSG:4326. Scale ~0.01 deg.  
**Responsible Script:** [`03_scripts/01_gee_export/01_export_s5p_ch4.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/01_gee_export/01_export_s5p_ch4.py)
