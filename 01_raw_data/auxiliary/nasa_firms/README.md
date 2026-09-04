# AUXILIARY/NASA_FIRMS Data Archive

**Purpose:** NASA FIRMS active fire and thermal anomaly data (MODIS & VIIRS 375m).  
**Pipeline Role:** Identifies crop residue burning episodes (post-monsoon paddy in Punjab/Haryana, pre-monsoon in Central India).  
**Input Prerequisites:** NASA Earthdata FIRMS CSV download with FRP (Fire Radiative Power): https://firms.modaps.eosdis.nasa.gov/  
**Expected Files:** `FIRMS_India_2020_2025.csv containing latitude, longitude, acq_date, frp, confidence.`  
**Governance Rules:** Filter for high-confidence detections (>80% or nominal/high).  
**Responsible Script:** [`03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py)
