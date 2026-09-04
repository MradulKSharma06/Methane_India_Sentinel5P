# VECTOR_HOTSPOTS Processed Archive

**Purpose:** Vectorized hotspot polygons, persistent enhancement contours, and centroid point layers.  
**Pipeline Role:** Identifies persistent methane emission clusters for multi-layer land-use and facility attribution.  
**Input Prerequisites:** Multi-year and seasonal anomaly rasters from anomalies/.  
**Expected Files:** `CH4_Hotspots_India_2020-2025_Sigma2.shp / .geojson, Hotspot_Centroids_Attributes.csv.`  
**Governance Rules:** Hotspot threshold criteria: enhancement > 2.0 * spatial standard deviation (2-sigma threshold).  
**Responsible Script:** [`03_scripts/02_preprocessing/03_compute_ch4_anomalies.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/02_preprocessing/03_compute_ch4_anomalies.py)
