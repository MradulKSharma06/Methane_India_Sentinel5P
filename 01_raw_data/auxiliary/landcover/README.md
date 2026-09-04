# AUXILIARY/LANDCOVER Data Archive

**Purpose:** High-resolution land cover reference datasets (ESA WorldCover 10m and MODIS MCD12Q1).  
**Pipeline Role:** Provides ground-truth land surface categorization to attribute methane anomalies (cropland vs. wetlands vs. urban).  
**Input Prerequisites:** GEE Export or direct Copernicus download. GeoTIFF format in EPSG:4326.  
**Expected Files:** `WorldCover_India_10m.tif, MODIS_MCD12Q1_Annual_2020_2025.tif.`  
**Governance Rules:** Preserve original class integer codes (see 00_docs/data_dictionary.md).  
**Responsible Script:** [`03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py)
