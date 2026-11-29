# Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)

**Author:** Mradul Krishn Sharma (Department of Civil Engineering, NIT Trichy)  
**Academic Advisor:** Dr. Leksmi Mohan, Assistant Professor (Department of Civil Engineering, NIT Trichy)  
**Full Monograph:** [Methane_India_Research_Paper.pdf](06_thesis_and_presentation/Methane_India_Research_Paper.pdf) (28 Pages, Nov 2026)

[![Study Window](https://img.shields.io/badge/Study%20Window-2020--2025%20(72%20Months%20Completed)-brightgreen.svg)](#)
[![Satellite: Sentinel-5P](https://img.shields.io/badge/Satellite-Sentinel--5P%20TROPOMI-blue.svg)](https://sentinels.copernicus.eu/web/sentinel/missions/sentinel-5p)
[![Atmospheric Transport](https://img.shields.io/badge/Transport-NOAA%20HYSPLIT%20%2F%20GDAS-orange.svg)](https://www.ready.noaa.gov/HYSPLIT.php)
[![Inventory: EDGAR](https://img.shields.io/badge/Inventory-EDGAR%20v8.0-yellow.svg)](https://edgar.jrc.ec.europa.eu/)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-informational.svg)](https://www.python.org/)

---

## 1. Completed Research Summary & Dataset Coverage

* **Domain & Resolution:** 72 consecutive months (Jan 2020 – Dec 2025) across **2,386,368 land grid cells** at **0.01° (~1.11 km)** spatial resolution (~3.287 × 10⁶ km²).
* **Secular Growth Trend:** Quantified national atmospheric methane growth at **+9.41 ± 0.95 ppb/yr** (**R² = 0.811, p < 0.0001**) over 6 annual cycles with strict quality filtering (`qa_value > 0.5`).
* **Sectoral Attribution:** Integrated multi-pollutant stoichiometry ($\text{NO}_2$, $\text{CO}$), **ECMWF ERA5-Land** meteorology, **351 NOAA HYSPLIT** dispersion trajectories, and **Geographically Weighted Regression (R² = 0.741)** with **EDGAR v8.0** inventories, isolating biogenic agriculture (**74.2%**) and coal mining (**14.2%**) drivers.

| Subsystem / Layer | Scope | Status | Repository Location |
|:---|:---:|:---:|:---|
| **S5P $XCH_4, NO_2, CO$ & ERA5-Land** | 2020–2025 (72 Months) | 🟢 Completed | Scripts in `03_scripts/01_gee_export/` |
| **Data Validation & QA/QC Audits** | 8 Scripts + 7 Reports | 🟢 Completed | [`03_scripts/00_data_validation/`](03_scripts/00_data_validation/) & [`data_validation_report/`](06_thesis_and_presentation/data_validation_report/00_overview_and_summary_table.md) |
| **Data Dictionary & Methodology** | Full Specs & Notes | 🟢 Completed | [`00_docs/`](00_docs/data_dictionary.md) & [`methodology_notes/`](06_thesis_and_presentation/methodology_notes/) |
| **GWR & Sectoral Attribution** | District & EDGAR v8.0 | 🟢 Completed | `03_scripts/03_attribution/` |
| **HYSPLIT Trajectory Clustering** | 351 Runs + Jharia Test | 🟢 Completed | `03_scripts/05_hysplit/` |
| **25 GIS Maps & 10 Analytical Charts** | Publication 300+ DPI | 🟢 Completed | `05_outputs/` |
| **28-Page Research Monograph** | Full Manuscript | 🟢 Completed | `06_thesis_and_presentation/Methane_India_Research_Paper.pdf` |

---

## 2. Research Objective & Hypotheses

This project maps, attributes, and validates atmospheric methane enhancements across India using Sentinel-5P TROPOMI data at peer-reviewed publication standard.

```
+---------------------------------------------------------------------------------------------------+
|                                      KEY SCIENTIFIC OBJECTIVES                                    |
+---------------------------------------------------------------------------------------------------+
|  [H1] TERRAIN-TRANSPORT BIAS AT JHARIA COALFIELD                                                  |
|       Evaluate whether Chota Nagpur Plateau boundary-layer meteorology causes coalbed methane     |
|       from Jharia to be systematically under-attributed and vented into downwind Gangetic farms.  |
|                                                                                                   |
|  [H2] CO-POLLUTANT SOURCE DISCRIMINATION                                                          |
|       Quantify multi-pollutant correlations (dCH4/dNO2 for coal/thermal, dCH4/dCO for fire) and  |
|       isolate biogenic landfill super-emitters via high-CH4/low-NO2 signatures.                   |
|                                                                                                   |
|  [H3] RESOLVING EDGAR SECTORAL DIVERGENCE                                                         |
|       Reconcile satellite-inferred fluxes against EDGAR v8.0 specifically by IPCC sector:         |
|       1B1 (Coal), 4A (Enteric Fermentation), 4C (Rice Cultivation), and 6A (Solid Waste,          |
|       testing the 1.4-2.6x landfill underestimation finding from Maasakkers et al. 2022).         |
|                                                                                                   |
|  [H4] SOUTHWEST MONSOON OBSERVATION GAP                                                           |
|       Numerically quantify valid quality-filtered pixel density to bound observational confidence.|
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Fixed Study Seasons
| Season Code | Season Name | Months Included | Meteorological Characteristics |
|:---:|:---:|:---:|:---|
| **`Winter`** | Winter | December – February (DJF) | Shallow boundary layer, nocturnal inversions, biomass smoke |
| **`PreMonsoon`** | Pre-Monsoon | March – May (MAM) | High temperatures, deep convective mixing, dry soils |
| **`Monsoon`** | Southwest Monsoon | June – September (JJAS) | Heavy cloud gap, persistent precipitation, flooded paddies |
| **`PostMonsoon`** | Post-Monsoon | October – November (ON) | Paddy harvesting, crop residue fires, stable inversion |

---

## 4. Master Directory Structure

```
d:/Projects/Methane_India_Sentinel5P_ResearchPaper/
|
+-- 00_docs/                          <- Metadata schemas, data dictionary & bibliography
|   +-- data_dictionary.md            <- Schema: variables, bands, units, resolutions, sentinels
|   +-- landfill_methane_guide.md     <- Addendum: Landfill methane sources, sites & workflows
|   +-- references.bib                <- Master BibTeX database (17 cited papers)
|   +-- reading_log.xlsx              <- Literature review workbook
|   +-- reading_log.csv / .md         <- Literature tracking matrices
|
+-- 01_raw_data/                      <- [217 FILES, 2.78 GB] STRICTLY WRITE-ONCE / READ-ONLY
|   +-- gee_exports/                  <- S5P CH4, NO2, CO, and ERA5-Land rasters (2021-2023 ready)
|   +-- auxiliary/                    <- GEM Coal Mines, Landfills (12 sites + OSM), EDGAR, FIRMS
|   +-- boundaries/                   <- Census 2011 Country, State, and District shapefiles
|   +-- gdas_meteorology/             <- NOAA ARL GDAS1 atmospheric files for HYSPLIT
|   +-- validation/                   <- TCCON and GOSAT cross-validation data
|
+-- 02_processed_data/                 <- INTERMEDIATE REPRODUCIBLE SCIENTIFIC ARTIFACTS
|   +-- quality_filtered/             <- QA-verified rasters with nodata = -9999.0
|   +-- rasters_clipped/              <- Rasters clipped to standardized India boundary
|   +-- anomalies/                    <- Absolute & relative anomalies vs. baseline
|   +-- vector_hotspots/              <- Extracted 2-sigma hotspot contours & centroids
|   +-- tabular_time_series/          <- Monthly & seasonal zonal stats by district/state
|   +-- attribution/                  <- District attribution matrices (compound key joins)
|   +-- statistics/                   <- Sen's slope, ANOVA, correlation tables
|   +-- hysplit/                      <- Trajectory GeoJSONs and gridded PSCF/CWT probability
|
+-- 03_scripts/                       <- MODULAR AUTOMATION PIPELINE (PYTHON & GEE API)
|   +-- requirements.txt              <- Geospatial scientific Python dependencies
|   +-- env_log.txt                   <- Reproducibility environment log
|   +-- 01_gee_export/                <- GEE export scripts
|   +-- 02_preprocessing/             <- QA/QC audit, clipping, anomalies, zonal extraction
|   +-- 03_attribution/               <- Compound key joins, EDGAR extraction, facility overlays
|   +-- 04_statistics/                <- Monsoon cloud gap, Sen's slope, ANOVA, correlations
|   +-- 05_hysplit/                   <- HYSPLIT trajectory setup, PSCF/CWT, Jharia bias test
|
+-- 04_gis_workspace/                 <- CARTOGRAPHIC VISUALIZATION & GIS INTEGRATION
|   +-- Methane_India_Master.qgz      <- Master QGIS 3.x project file (pre-styled layers)
|
+-- 05_outputs/                       <- FINAL PUBLICATION-GRADE MEDIA (300+ DPI, VECTOR PDF/SVG)
|   +-- maps/                         <- High-resolution maps
|   +-- charts/                       <- Statistical charts and scatterplots
|   +-- tables/                       <- Formatted CSV and LaTeX summary tables
|
+-- 06_thesis_and_presentation/       <- MANUSCRIPT DRAFTS, DEFENSE SLIDES & ASSETS
    +-- chapters/                     <- Five core dissertation chapters in Markdown
    +-- slides/                       <- Defense presentation slide structure
    +-- figures_final/                <- Publication-ready compiled high-resolution figures
```

---

## 5. Standardized Naming Convention
Every file strictly follows:
$$\mathbf{\{Variable\}\_\{Aggregation\}\_\{Region\}\_\{Period\}\_\{StepTag\}.ext}$$

- Monthly: `CH4_Monthly_India_2021-01.tif`
- Seasonal: `CH4_Seasonal_India_2023-Monsoon.tif`
- Compound Join: `Attribution_DistrictMatrix_India_2021-2023_CompoundJoined.csv`

---

## 6. Execution Quickstart

```powershell
# 1. Audit newly ingested raw rasters
python 03_scripts/02_preprocessing/01_qa_qc_raster_check.py

# 2. Clip and resample to standardized India boundary
python 03_scripts/02_preprocessing/02_clip_resample_rasters.py

# 3. Compute baseline climatology and spatial anomalies
python 03_scripts/02_preprocessing/03_compute_ch4_anomalies.py

# 4. Extract district-level zonal time series (compound key validated)
python 03_scripts/02_preprocessing/04_extract_zonal_timeseries.py

# 5. National OSM Landfill extraction
python 03_scripts/03_attribution/pull_osm_landfills.py
```

---

## 7. Mandatory Governance & Quality Assurance Rules

| ID | Domain | Strict Rule | Rationale |
|:---:|:---|:---|:---|
| **R1** | **Raw Data Integrity** | `01_raw_data/` is strictly **write-once and read-only**. | Protects raw source integrity. No script may write, modify, or delete raw data. |
| **R2** | **Full Provenance** | Every file in `05_outputs/` and `06_thesis_and_presentation/` must be generated by a script in `03_scripts/`. | Eliminates manual edits and ensures 100% scientific reproducibility. |
| **R3** | **Compound Spatial Joins** | Spatial tables **must** join on compound keys (`ST_CODE` + `DT_CODE`), never on district names. | Prevents Cartesian explosions caused by duplicate district names (e.g., Bilaspur, Aurangabad, Hamirpur). |
| **R4** | **In-GEE Quality Filtering** | `qa_value >= 0.5` must be applied inside the GEE export script prior to spatial/temporal reducers. | Post-filtering composited rasters retains corrupted pixels and creates severe bias. |
| **R5** | **Coordinate System** | All exported and processed spatial data must use **`EPSG:4326` (WGS 84)**. | Prevents silent CRS projection errors when combining satellite rasters with boundaries. |
| **R6** | **Nodata & Sentinel Consistency** | Explicitly define `nodata = -9999.0` or `np.nan`; never mix sentinels. | Unchecked sentinel values distort spatial statistics, means, and regressions. |
| **R7** | **Physical Units Clarity** | Never combine or compare mismatched units. Always state units: $XCH_4$ in `ppb`, $NO_2/CO$ in $mol/m^2$, wind in $m/s$, emissions in $Tg/a$ or $kg/m^2/s$. | Prevents physical unit conflation across atmospheric column densities and mixing ratios. |
| **R8** | **Landfill Source Discrimination** | Landfill attribution requires multi-pollutant isolation: $\Delta XCH_4 > 0$ with $\Delta NO_2 \approx 0$. | Accurately discriminates anaerobic dumpsite venting from fossil combustion and crop burning. |

---

## 8. Priority Reading & Bibliography

This project addresses key research gaps identified across recent literature. Full BibTeX entries are in [`00_docs/references.bib`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/references.bib) and literature summaries are in [`00_docs/reading_log.md`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/00_docs/reading_log.md).

1. **Mathew et al. (2026)** — *Leveraging TROPOMI observations and WRF-GHG modeling towards improving methane emission assessments in India*. [DOI: 10.5194/acp-26-4453-2026](https://doi.org/10.5194/acp-26-4453-2026)
2. **Zheng et al. (2026)** — *Methane transport from the world's densest fossil source region systematically biases satellite-based emission estimates*. [DOI: 10.21203/rs.3.rs-10557698/v1](https://doi.org/10.21203/rs.3.rs-10557698/v1)
3. **Deepshikha et al. (2025)** — *Regional Trends and Spatial Gradients of Total Column Methane over India, China, and USA*. [DOI: 10.1021/acs.est.4c06201](https://doi.org/10.1021/acs.est.4c06201)
4. **Siddiqui et al. (2024)** — *Detecting Methane Emissions from Space Over India: Analysis Using EMIT and Sentinel-5P TROPOMI Datasets*. [DOI: 10.1007/s12524-024-01925-y](https://doi.org/10.1007/s12524-024-01925-y)
5. **Suthar et al. (2024)** — *Analyzing methane emissions in five Indian cities using TROPOMI data from sentinel-5 precursor satellite*. [DOI: 10.1016/j.uclim.2024.102174](https://doi.org/10.1016/j.uclim.2024.102174)
6. **Liu et al. (2026)** — *Recent advances in TROPOMI-based methane source detection: a systematic review*. [DOI: 10.1080/15481603.2026.2650822](https://doi.org/10.1080/15481603.2026.2650822)
7. **Balasus et al. (2023)** — *A blended TROPOMI+GOSAT satellite data product for atmospheric methane using machine learning*. [DOI: 10.5194/amt-16-3787-2023](https://doi.org/10.5194/amt-16-3787-2023)
8. **Dubey et al. (2023)** — *Comparing satellite methane measurements to inventory estimates: A Canadian case study*. [DOI: 10.1016/j.aeaoa.2022.100198](https://doi.org/10.1016/j.aeaoa.2022.100198)
9. **Song et al. (2023)** — *Spatial and Temporal Variations of Atmospheric CH4 in Monsoon Asia Detected by Satellite Observations of GOSAT and TROPOMI*. [DOI: 10.3390/rs15133389](https://doi.org/10.3390/rs15133389)
10. **Hari et al. (2022)** — *Then and Now: COVID-19 Pandemic Lockdown Misfire Atmospheric Methane over India*. [DOI: 10.4209/aaqr.210354](https://doi.org/10.4209/aaqr.210354)
11. **Sha et al. (2021)** — *Validation of methane and carbon monoxide from Sentinel-5 Precursor using TCCON and NDACC-IRWG stations*. [DOI: 10.5194/amt-14-6249-2021](https://doi.org/10.5194/amt-14-6249-2021)
12. **Qu et al. (2021)** — *Global distribution of methane emissions: a comparative inverse analysis of observations from TROPOMI and GOSAT*. [DOI: 10.5194/acp-21-14159-2021](https://doi.org/10.5194/acp-21-14159-2021)
13. **Lorente et al. (2021)** — *Methane retrieved from TROPOMI: improvement of the data product and validation of the first 2 years of measurements*. [DOI: 10.5194/amt-14-665-2021](https://doi.org/10.5194/amt-14-665-2021)
14. **De Gouw et al. (2020)** — *Daily Satellite Observations of Methane from Oil and Gas Production Regions in the United States*. [DOI: 10.1038/s41598-020-57678-4](https://doi.org/10.1038/s41598-020-57678-4)
15. **Tundam et al. (2026)** — *Remote Sensing of El Niño–Southern Oscillation Impact on Methane Flux Potential from Rice Cultivation in Thailand*. [DOI: 10.3390/environments13060320](https://doi.org/10.3390/environments13060320)
16. **Maasakkers et al. (2022)** — *Using satellites to uncover large methane emissions from landfills*. [DOI: 10.1126/sciadv.abn9683](https://doi.org/10.1126/sciadv.abn9683)
17. **Dogniaux et al. (2025)** — *Global satellite survey reveals uncertainty in landfill methane emissions*. [DOI: 10.1038/s41586-025-09683-8](https://doi.org/10.1038/s41586-025-09683-8)
