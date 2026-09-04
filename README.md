# Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)

[![Data: Sentinel-5P TROPOMI](https://img.shields.io/badge/Satellite-Sentinel--5P%20TROPOMI-blue.svg)](https://sentinels.copernicus.eu/web/sentinel/missions/sentinel-5p)
[![Platform: Google Earth Engine](https://img.shields.io/badge/Compute-Google%20Earth%20Engine-green.svg)](https://earthengine.google.com/)
[![Trajectory: NOAA HYSPLIT](https://img.shields.io/badge/Atmospheric%20Transport-NOAA%20HYSPLIT%20%2F%20GDAS-orange.svg)](https://www.ready.noaa.gov/HYSPLIT.php)
[![Inventory: EDGAR v8.0](https://img.shields.io/badge/Inventory-EDGAR%20v8.0%20FT2022-yellow.svg)](https://edgar.jrc.ec.europa.eu/)
[![Validation: TCCON / GOSAT](https://img.shields.io/badge/Validation-TCCON%20%7C%20GOSAT-purple.svg)](https://tccon-wiki.caltech.edu/)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-informational.svg)](https://www.python.org/)
[![Reproducibility: Pipeline](https://img.shields.io/badge/Reproducibility-End--to--End%20Automated-brightgreen.svg)](#)

---

## 1. Executive Summary & Research Scope

Atmospheric methane ($CH_4$) is a potent short-lived climate pollutant with a global warming potential exceeding 80 times that of carbon dioxide ($CO_2$) over a 20-year horizon. India represents one of the world's most significant yet observationally under-constrained methane emission landscapes, characterized by a complex superposition of:
1. **Intense agricultural sources**: extensive paddy rice cultivation with prolonged flooding, enteric fermentation from the world's largest livestock population, and seasonal crop-residue open burning.
2. **Heavy fossil energy extraction**: underground and opencast coal mining clusters concentrated in the Damodar, Son, and Mahanadi river valleys.
3. **Rapidly urbanizing waste streams**: unmanaged open municipal solid waste dumps and wastewater discharge.

Despite its global significance, research over India faces persistent methodological obstacles:
- India completely lacks a continuous surface in-situ methane monitoring network.
- Persistent heavy cloud cover during the Southwest Monsoon creates acute satellite observation data gaps.
- Standard long-term satellite temporal averaging suffers from suspected **terrain-transport bias**—a phenomenon demonstrated in Shanxi, China (Zheng et al., 2026), where thermal mountain-plain venting and nocturnal drainage winds systematically transport coal-mine plume emissions downwind into agricultural plains, causing coal basins to be severely under-attributed (-37%) and downwind agriculture to be inflated (+59%).

This research project conducts an end-to-end, publication-grade investigation covering the 6-year period **2020–2025** (encompassing 5 complete monsoon cycles) using high-resolution TROPOspheric Monitoring Instrument (TROPOMI) retrievals aboard the Copernicus Sentinel-5 Precursor (S5-P) satellite, synergized with ERA5-Land reanalysis, NOAA GDAS-driven HYSPLIT trajectory modeling, and sectoral bottom-up inventories.

---

## 2. Core Research Objectives & Scientific Questions

```
+---------------------------------------------------------------------------------------------------+
|                                   RESEARCH OBJECTIVES & HYPOTHESES                                |
+---------------------------------------------------------------------------------------------------+
|  [Q1] SPATIAL-TEMPORAL DYNAMICS                                                                   |
|       What are the multi-year trends, seasonal amplitudes, and data-density constraints of XCH4   |
|       over India when filtered at strict retrieval quality (qa_value >= 0.5)?                     |
|                                                                                                   |
|  [Q2] TERRAIN-TRANSPORT BIAS HYPOTHESIS AT JHARIA COALFIELD                                       |
|       Does complex terrain and regional boundary-layer meteorology over the Chota Nagpur Plateau  |
|       cause coal-mining emissions at the Jharia coalfield to be under-attributed and misallocated |
|       to downwind agricultural areas in West Bengal and Bihar?                                    |
|                                                                                                   |
|  [Q3] MULTI-POLLUTANT ATTRIBUTION                                                                 |
|       Can co-emitted tracer columns (NO2 for thermal/industrial combustion, CO for biomass/paddy |
|       burning) quantitatively discriminate biogenic vs. pyrogenic vs. fossil methane anomalies?   |
|                                                                                                   |
|  [Q4] BOTTOM-UP VS. TOP-DOWN DIVERGENCE                                                            |
|       How do satellite-inferred hotspot enhancements compare against EDGAR v8.0 inventories       |
|       disaggregated strictly by IPCC sub-sector (1B1 solid fuels, 4A enteric, 4C rice, 6 waste)?  |
+---------------------------------------------------------------------------------------------------+
```

---

## 3. Fixed Study Parameters & Definitions

### 3.1 Temporal Window
- **Study Period:** January 1, 2020 – December 31, 2025 (6 full years, 5 full monsoon cycles).
- **Baseline Climatology Period:** 2020–2022 multi-year composite (used for calculating absolute and relative spatial anomalies).

### 3.2 Standardized Seasonal Boundaries
In atmospheric and remote sensing research over South Asia, arbitrary seasonal boundaries distort monsoon transition dynamics. All scripts and analyses enforce the following **fixed seasonal definitions**:

| Season Code | Season Name | Months Included | Meteorological Characteristics |
|:---:|:---:|:---:|:---|
| **`Winter`** | Winter | December – February (DJF) | Shallow boundary layer, nocturnal inversions, peak biomass burning in IGP |
| **`PreMonsoon`** | Pre-Monsoon (Summer) | March – May (MAM) | Intense solar insolation, deep convective mixing, high temperatures, dry soil |
| **`Monsoon`** | Southwest Monsoon | June – September (JJAS) | Heavy cloud cover, persistent precipitation, peak rice cultivation flooding |
| **`PostMonsoon`** | Post-Monsoon (Autumn) | October – November (ON) | Paddy harvesting, residue burning (Punjab/Haryana), stable boundary layer |

---

## 4. Methodological Workflow & Architecture

```mermaid
flowchart TD
    subgraph S1["1. Satellite & Meteorological Acquisition"]
        A1["Copernicus S5P TROPOMI L3<br/>XCH4 (qa_val >= 0.5)"] --> B1["Multi-orbit Composites<br/>(Monthly, Seasonal, Annual)"]
        A2["S5P TROPOMI NO2 & CO<br/>(Tropospheric / Total Column)"] --> B2["Seasonal Co-pollutant Grids"]
        A3["ECMWF ERA5-Land<br/>(u10, v10, tp, blh)"] --> B3["Surface Meteorology Grids"]
        A4["NOAA ARL GDAS1<br/>(1.0 deg 3D Wind Fields)"] --> B4["Trajectory Input Archive"]
    end

    subgraph S2["2. Quality Assurance & Preprocessing"]
        B1 --> C1["Resampling & Boundary Harmonization<br/>(EPSG:4326, 0.01 deg Scale)"]
        B2 --> C1
        B3 --> C1
        C1 --> C2["Multi-year Baseline &<br/>Anomaly Calculation"]
        C1 --> C3["Seasonal Data-Density &<br/>Monsoon Gap Quantification"]
    end

    subgraph S3["3. Source Attribution & Spatial Analytics"]
        C2 --> D1["Hotspot Extraction & Vectorization<br/>(Sigma-threshold Anomaly Contours)"]
        D1 --> D2["Compound Key Spatial Join<br/>(ST_CODE + DT_CODE -> Census 2011)"]
        D2 --> D3["Multi-layer Attribution Overlay<br/>(GEM Coal Mines, WorldCover, FIRMS)"]
        B2 --> D4["Co-pollutant Ratio Mapping<br/>(dCH4/dNO2 and dCH4/dCO)"]
    end

    subgraph S4["4. Atmospheric Transport & Bias Diagnostics"]
        B4 --> E1["72-hour HYSPLIT Backward Trajectories<br/>(500m, 1000m, 1500m AGL)"]
        E1 --> E2["Trajectory Clustering &<br/>PSCF / CWT Source Weighting"]
        E2 --> E3["Jharia Terrain-Transport Bias Test<br/>(Shanxi-analogue EOF & Dispersion)"]
    end

    subgraph S5["5. Statistical Modeling & Sectoral Synthesis"]
        C2 --> F1["Non-parametric Trend Analysis<br/>(Mann-Kendall & Sen's Slope w/ 95% CI)"]
        C1 --> F2["Seasonal Significance Testing<br/>(ANOVA & Kruskal-Wallis)"]
        D3 --> F3["EDGAR Sectoral Disaggregation<br/>(IPCC 1B1, 4A, 4C, 6A Comparison)"]
        F1 --> G1["Final Publication Maps, Charts & Chapter Artifacts"]
        F2 --> G1
        F3 --> G1
        E3 --> G1
    end

    style S1 fill:#f0f4f8,stroke:#2b6cb0,stroke-width:1px
    style S2 fill:#edf2f7,stroke:#4a5568,stroke-width:1px
    style S3 fill:#e6fffa,stroke:#319795,stroke-width:1px
    style S4 fill:#fefcbf,stroke:#d69e2e,stroke-width:1px
    style S5 fill:#feebc8,stroke:#dd6b20,stroke-width:1px
```

---

## 5. Master Directory Structure

```
d:/Projects/Methane_India_Sentinel5P_ResearchPaper/
|
+-- 00_docs/                          <- Project documentation, metadata schemas, and literature base
|   +-- README.md                     <- Detailed guide to documentation resources
|   +-- folder_description.txt        <- Standardized ASCII folder descriptor
|   +-- data_dictionary.md            <- Complete catalog of variables, bands, units, and resolutions
|   +-- references.bib                <- Full BibTeX bibliography (15 core cited peer-reviewed papers)
|   +-- reading_log.csv               <- Tabular literature tracking matrix
|   +-- reading_log.md                <- Formatted literature synthesis and research gap matrix
|
+-- 01_raw_data/                      <- STRICTLY READ-ONLY / WRITE-ONCE RAW ARCHIVE
|   +-- README.md
|   +-- folder_description.txt
|   +-- gee_exports/                  <- Direct raster outputs from Google Earth Engine
|   |   +-- ch4_monthly/              <- Quality-filtered (qa_val >= 0.5) monthly composites
|   |   +-- ch4_seasonal/             <- 4-season composites (Winter, PreMonsoon, Monsoon, PostMonsoon)
|   |   +-- ch4_yearly/               <- Annual mean XCH4 composites (2020-2025)
|   |   +-- no2_seasonal/             <- S5P tropospheric NO2 seasonal composites
|   |   +-- co_seasonal/              <- S5P total column CO seasonal composites
|   |   +-- era5_meteorology/         <- ERA5-Land u10, v10, total precipitation, boundary layer height
|   |   +-- export_logs/              <- JSON sidecars detailing export parameters per raster
|   |       +-- export_template.json  <- Master metadata logging template
|   +-- gdas_meteorology/             <- NOAA ARL GDAS 1.0-degree meteorological files for HYSPLIT
|   +-- auxiliary/                    <- External thematic geospatial layers
|   |   +-- landcover/                <- ESA WorldCover (10m) and MODIS MCD12Q1
|   |   +-- coal_mines/               <- Global Energy Monitor (GEM) Global Coal Mine Tracker
|   |   +-- edgar_inventory/          <- EDGAR v8.0 gridded emissions disaggregated by IPCC sector
|   |   +-- nasa_firms/               <- MODIS/VIIRS Active Fire & Fire Radiative Power (FRP)
|   |   +-- livestock/                <- Gridded Livestock of the World (GLW v4)
|   |   +-- rice_crop_calendar/       <- IRRI / ICAR state-level sowing, transplanting, and harvest calendar
|   |   +-- wetlands/                 <- WWF Global Lakes and Wetlands Database (GLWD)
|   +-- validation/                   <- Independent ground-truth and cross-sensor validation data
|   |   +-- tccon/                    <- TCCON network column measurements (nearest stations)
|   |   +-- gosat/                    <- GOSAT / blended TROPOMI+GOSAT products (Balasus et al.)
|   +-- boundaries/                   <- Administrative spatial boundaries (DataMeet / Census 2011)
|       +-- Country/                  <- National boundary shapefiles
|       +-- States/                   <- State boundary shapefiles with ST_CODE
|       +-- Districts/                <- District boundary shapefiles with ST_CODE and DT_CODE
|
+-- 02_processed_data/                 <- INTERMEDIATE REPRODUCIBLE SCIENTIFIC ARTIFACTS
|   +-- quality_filtered/             <- QA-verified rasters with explicit nodata masking
|   +-- rasters_clipped/              <- Rasters clipped to standardized India boundary buffer
|   +-- anomalies/                    <- Absolute and relative XCH4 anomaly rasters vs. baseline
|   +-- vector_hotspots/              <- Extracted hotspot polygons, centroids, and attributes
|   +-- tabular_time_series/          <- Zonal time-series CSVs aggregated at district/state levels
|   +-- attribution/                  <- District attribution matrices with compound join keys
|   +-- statistics/                   <- Statistical tables: trend slopes, ANOVA, correlation matrices
|   +-- hysplit/                      <- Atmospheric transport modeling artifacts
|       +-- trajectories/             <- Raw .tdump and converted GeoDataFrame backward trajectories
|       +-- pscf_cwt/                 <- Potential Source Contribution Function and CWT raster grids
|
+-- 03_scripts/                       <- MODULAR AUTOMATION PIPELINE (PYTHON & GEE API)
|   +-- requirements.txt              <- Pinned geospatial scientific Python dependencies
|   +-- env_log.txt                   <- Environment details, versions, and execution records
|   +-- 01_gee_export/                <- Google Earth Engine export drivers
|   +-- 02_preprocessing/             <- Ingestion, QA verification, clipping, anomaly generation
|   +-- 03_attribution/               <- Spatial joins, land-cover/mine overlay, EDGAR extraction
|   +-- 04_statistics/                <- Mann-Kendall, Sen's slope, Kruskal-Wallis, co-pollutant stats
|   +-- 05_hysplit/                   <- HYSPLIT trajectory setup, PSCF/CWT, Jharia terrain-bias test
|
+-- 04_gis_workspace/                 <- CARTOGRAPHIC VISUALIZATION & GIS INTEGRATION
|   +-- README.md
|   +-- folder_description.txt
|   +-- Methane_India_Master.qgs      <- Configured QGIS project file (EPSG:4326, standardized symbology)
|
+-- 05_outputs/                       <- FINAL PUBLICATION-GRADE MEDIA (300+ DPI, VECTOR PDF/SVG)
|   +-- maps/                         <- Publication maps (spatial distribution, hotspots, trajectories)
|   +-- charts/                       <- Statistical figures (time series, scatter plots, seasonal boxes)
|   +-- tables/                       <- LaTeX and CSV summary tables for manuscript insertion
|
+-- 06_thesis_and_presentation/       <- MANUSCRIPT DRAFTS, DEFENSE SLIDES & ASSETS
    +-- chapters/                     <- Five core dissertation/paper chapters in Markdown
    +-- slides/                       <- Presentation outline, slide structures, and talking points
    +-- figures_final/                <- Publication-ready compiled high-resolution figures
```

---

## 6. Standardized File Naming Convention

To prevent downstream script failures and ensure automated batch processing across all scripts, every file must adhere to the following naming convention:

$$\mathbf{\{Variable\}\_\{Aggregation\}\_\{Region\}\_\{Period\}\_\{StepTag\}.ext}$$

### Rules:
1. **Case:** Strict `PascalCase` or `snake_case` (no spaces, special characters, or spaces).
2. **Variable:** `CH4`, `NO2`, `CO`, `U10`, `V10`, `TP`, `Hotspot`, `Attribution`.
3. **Aggregation:** `Monthly`, `Seasonal`, `Yearly`, `MultiYear`.
4. **Region:** Admin name or compound code (`India`, `Jharia`, `GangeticPlain`, `ST10_DT05`).
5. **Period:**
   - Monthly: `YYYY-MM` (e.g., `2023-06`, never `June_2023`).
   - Seasonal: `YYYY-Season` (e.g., `2022-Monsoon`, `2024-Winter`).
   - Yearly: `YYYY` (e.g., `2021`).
   - Baseline: `YYYY_to_YYYY` (e.g., `Baseline_2020_to_2022`).
6. **Step Tag (Processed files only):** `QAfiltered`, `Clipped`, `AbsAnomaly`, `RelAnomaly`, `CompoundJoined`.

#### Canonical Examples:
- `CH4_Monthly_India_2021-01_QAfiltered.tif`
- `CH4_Seasonal_India_2023-Monsoon_AbsAnomaly.tif`
- `Attribution_DistrictMatrix_India_2020-2025_CompoundJoined.csv`
- `Trajectory_HYSPLIT_Jharia_2023-11-04_72h_500m.geojson`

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
