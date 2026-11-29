# 03_ATTRIBUTION Module

**Purpose:** Compound key spatial joins, sectoral EDGAR inventory disaggregation, and multi-layer hotspot overlay.  
**Pipeline Role:** Links methane enhancements to specific economic sectors (coal mining, paddy, livestock, waste).  
**Input Prerequisites:** Processed zonal time series, Census 2011 boundaries, GEM Coal Tracker, WorldCover 10m, EDGAR v8.0.  
**Scripts Contained:** `01_build_district_attribution_matrix.py`, `02_extract_edgar_sectors.py`, `03_hotspot_landcover_mine_overlay.py`, `pull_osm_landfills.py`  
**Governance Rules:** HARD RULE: MUST JOIN ON COMPOUND KEY (ST_CODE + DT_CODE) AND ASSERT ROW COUNT MATCHES EXPECTED DISTRICTS. Enforce CH4-high / NO2-low co-pollutant discrimination for waste-sector dumpsite attribution.  
**Responsible Pipeline Stage:** Executed third in pipeline.
