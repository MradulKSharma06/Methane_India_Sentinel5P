# AUXILIARY/LIVESTOCK Data Archive

**Purpose:** Gridded Livestock of the World (GLW v4) spatial density distributions.  
**Pipeline Role:** Allows isolation of enteric fermentation methane contributions from rural ruminant populations.  
**Input Prerequisites:** GeoTIFF rasters from FAO / livestock.geo-wiki.org (heads per square kilometer).  
**Expected Files:** `GLW4_DA_Bovines_India.tif, GLW4_DA_Buffaloes_India.tif, GLW4_DA_SmallRuminants_India.tif.`  
**Governance Rules:** Maintain density units (heads/km2) and align with district polygons.  
**Responsible Script:** [`03_scripts/03_attribution/01_build_district_attribution_matrix.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/01_build_district_attribution_matrix.py)
