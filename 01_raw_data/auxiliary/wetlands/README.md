# AUXILIARY/WETLANDS Data Archive

**Purpose:** WWF Global Lakes and Wetlands Database (GLWD) and national wetland inventories (SAC/ISRO).  
**Pipeline Role:** Enables masking and differentiation of natural wetland methane fluxes from anthropogenic paddy/mine sources.  
**Input Prerequisites:** GLWD Level 3 GeoTIFF / Shapefile from WWF: https://www.worldwildlife.org/pages/global-lakes-and-wetlands-database  
**Expected Files:** `GLWD_Level3_India.tif / .shp representing permanent swamps, bogs, and marshes.`  
**Governance Rules:** Exclude natural wetland cells prior to attributing anthropogenic fossil/agricultural hotspots.  
**Responsible Script:** [`03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py)
