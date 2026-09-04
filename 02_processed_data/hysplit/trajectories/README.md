# HYSPLIT/TRAJECTORIES Processed Archive

**Purpose:** Parsed and standardized 72-hour HYSPLIT backward trajectories initiated from top anomaly days.  
**Pipeline Role:** Traces air parcel history backwards to identify geographical origin of methane plumes.  
**Input Prerequisites:** NOAA GDAS1 meteorology and top-decile methane anomaly event coordinates.  
**Expected Files:** `Trajectory_HYSPLIT_{Site}_{YYYY-MM-DD}_{AGL}m.geojson, Trajectory_Summary_Catalog.csv.`  
**Governance Rules:** Receptors: Jharia Coalfield, Central Gangetic Plain, Western Rice Belt. Arrival heights: 500m, 1000m, 1500m AGL.  
**Responsible Script:** [`03_scripts/05_hysplit/01_generate_hysplit_control.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/05_hysplit/01_generate_hysplit_control.py)
