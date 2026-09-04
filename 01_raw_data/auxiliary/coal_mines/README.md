# AUXILIARY/COAL_MINES Data Archive

**Purpose:** Global Energy Monitor (GEM) Global Coal Mine Tracker database for Indian coalfields.  
**Pipeline Role:** Provides spatial points, operational status, capacity, and basin identities (e.g., Jharia, Raniganj).  
**Input Prerequisites:** GEM Coal Mine Tracker CSV or GeoJSON download: https://globalenergymonitor.org/  
**Expected Files:** `GEM_CoalMines_India_2024.csv / .geojson with coordinates and mine metadata.`  
**Governance Rules:** Verify presence and operational status of Damodar Valley / Jharia coalfield entries.  
**Responsible Script:** [`03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py, 03_scripts/05_hysplit/03_jharia_terrain_bias_test.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/03_hotspot_landcover_mine_overlay.py, 03_scripts/05_hysplit/03_jharia_terrain_bias_test.py)
