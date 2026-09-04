# BOUNDARIES/DISTRICTS Data Archive

**Purpose:** District administrative boundary polygon layer for India (Census 2011 vintage).  
**Pipeline Role:** Critical spatial backbone for compound key joins (ST_CODE + DT_CODE) and district attribution matrix.  
**Input Prerequisites:** Shapefile / GeoJSON containing ST_CODE, ST_NAME, DT_CODE, and DT_NAME.  
**Expected Files:** `India_Districts_2011.shp (containing exactly 594 or 640 consistent Census 2011 districts).`  
**Governance Rules:** MANDATORY: COMP_KEY = ST_CODE + '_' + DT_CODE. Never join on district name string alone.  
**Responsible Script:** [`03_scripts/03_attribution/01_build_district_attribution_matrix.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/01_build_district_attribution_matrix.py)
