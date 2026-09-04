# Final Manuscript Figures Catalog (`figures_final/`)

This catalog tracks publication-grade figures compiled for insertion into manuscript chapters and journal publication.

| Figure ID | Target Chapter | Caption / Description | Responsible Script | Target Format |
|:---|:---:|:---|:---|:---:|
| `Fig01_StudyArea_S5P_Density` | Ch. 3 | Spatial extent of India, Census 2011 administrative boundaries, and seasonal observation data-density map showing the Southwest Monsoon cloud gap. | `03_scripts/04_statistics/01_seasonal_data_density.py` | PNG (300 DPI) / PDF |
| `Fig02_Seasonal_Composites_4Panel` | Ch. 4 | Multi-year seasonal mean $XCH_4$ composites across India (Winter, PreMonsoon, Monsoon, PostMonsoon) at 0.01° resolution. | `03_scripts/02_preprocessing/02_clip_resample_rasters.py` | Vector PDF |
| `Fig03_Trend_SensSlope_Map` | Ch. 4 | District-level Sen's slope trend estimates (ppb/year) with hatch-stippling indicating 95% statistical significance ($p < 0.05$). | `03_scripts/04_statistics/02_sens_slope_trend_analysis.py` | Vector PDF |
| `Fig04_Jharia_Terrain_Transport_Bias` | Ch. 4 | Spatial contrast of methane plumes over Jharia coalfield on stagnant vs. venting transport days, with HYSPLIT backward trajectories and PSCF probability contours. | `03_scripts/05_hysplit/03_jharia_terrain_bias_test.py` | Vector PDF |
| `Fig05_Copollutant_NO2_CO_Correlation` | Ch. 4 | Spatial correlation and regression scatterplots of $XCH_4$ anomalies vs. tropospheric $NO_2$ and total column $CO$. | `03_scripts/04_statistics/04_copollutant_correlation.py` | PNG (300 DPI) |
| `Fig06_EDGAR_Sectoral_Reconciliation` | Ch. 4 | Comparative stacked bar charts and spatial difference maps of satellite-inferred fluxes vs. EDGAR v8.0 broken down by IPCC sectors (1B1, 4A, 4C, 6A). | `03_scripts/03_attribution/02_extract_edgar_sectors.py` | Vector PDF |
