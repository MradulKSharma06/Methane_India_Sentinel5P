# AUXILIARY/EDGAR_INVENTORY Data Archive

**Purpose:** EDGAR v8.0 FT2022 gridded methane emission inventory disaggregated by IPCC category.  
**Pipeline Role:** Serves as the bottom-up reference inventory for top-down vs. bottom-up divergence analysis.  
**Input Prerequisites:** JRC EDGAR NetCDF/ASCII gridded downloads (0.1 x 0.1 deg): https://edgar.jrc.ec.europa.eu/  
**Expected Files:** `EDGAR_CH4_IPCC_1B1_SolidFuels.nc, IPCC_4A_Enteric.nc, IPCC_4C_Rice.nc, IPCC_6A_SolidWaste.nc.`  
**Governance Rules:** Extract by individual IPCC sector; do NOT rely solely on national aggregated totals.  
**Responsible Script:** [`03_scripts/03_attribution/02_extract_edgar_sectors.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/03_attribution/02_extract_edgar_sectors.py)
