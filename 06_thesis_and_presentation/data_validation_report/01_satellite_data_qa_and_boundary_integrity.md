# Section 1: Satellite Data Quality Assurance, Sovereign Boundary Integrity, and Resolution Harmonization

## 1.1 Quality-Assurance ($qa\_value$) Filtering in Sentinel-5P Level 3 Ingestion

A foundational requirement for tropospheric trace gas retrievals is the exclusion of cloud-contaminated, aerosol-corrupted, or low-albedo observations. The operational Sentinel-5P TROPOMI Level 2 methane product provides an internal quality flag ($qa\_value$) ranging from $0.0$ (no data / corrupted) to $1.0$ (highest quality clear-sky retrieval). The European Space Agency product user manual explicitly mandates that data users filter Level 2 observations to $qa\_value > 0.5$ to remove cloud-scattered soundings, extreme surface elevation discrepancies, and non-converged radiative transfer fits.

During the pre-flight verification of this research, the ingestion pipeline for Google Earth Engine's Level 3 collection (`COPERNICUS/S5P/OFFL/L3_CH4`) was subjected to architectural auditing. It was confirmed via Earth Engine catalog documentation and server-side band queries that Google Earth Engine ingests Sentinel-5P offline products using the European Space Agency's High-level Tool for Atmospheric Reconnaissance and Processing (HARP). During the spatial gridding stage (`bin_spatial`), the HARP ingestion script automatically applies the filter condition:
$$\text{bin\_spatial}(\text{filter} = (qa\_value > 0.5))$$
Because this quality threshold was evaluated prior to spatial binning, observations with $qa\_value \le 0.5$ were converted to `NaN` at the Level 3 ingestion stage. Consequently, the exported $XCH_4$ band (`CH4_column_volume_mixing_ratio_dry_air_bias_corrected`) contained only pre-screened, quality-certified observations.

To corroborate this ingestion property empirically, an audit script ([`01_qa_value_verification.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/01_qa_value_verification.py)) examined the frequency distributions of raw seasonal, monthly, and yearly GeoTIFF files across the Indian subcontinent:
- In the 2020 Pre-Monsoon seasonal composite, all $2,794,852$ valid pixels fell strictly between $1,772.0\text{ ppb}$ and $2,020.2\text{ ppb}$ (mean: $1,879.8\text{ ppb}$), with $100.00\%$ of valid soundings located within the physical atmospheric background envelope of $1,750\text{–}2,150\text{ ppb}$.
- In the 2024 Pre-Monsoon seasonal composite, encompassing $5,800,266$ valid pixels across the expanded domain, values ranged from $1,410.4\text{ ppb}$ to $2,017.4\text{ ppb}$ (mean: $1,924.7\text{ ppb}$), with $99.98\%$ of pixels falling within $1,750\text{–}2,150\text{ ppb}$. The fractional tail below $1,600\text{ ppb}$ ($0.002\%$) was confined entirely to glaciated mountain peaks along the northern trans-Himalayan bounding border.
- In the 2020 Annual composite ($3,459,100$ valid pixels), mixing ratios ranged from $1,753.4\text{ ppb}$ to $2,091.5\text{ ppb}$ (mean: $1,897.4\text{ ppb}$), with $100.00\%$ inside the valid envelope.

This empirical distribution confirmed that unphysical artifacts ($< 1,000\text{ ppb}$ or $> 3,000\text{ ppb}$) were entirely absent from the Level 3 exports, substantiating the pre-filtered nature of the ingested data.

## 1.2 Sovereign Boundary Integrity: Elimination of Northern Territorial Truncation

In spatial geospatial analyses involving the Indian subcontinent, standard global administrative boundary repositories (such as the FAO Global Administrative Unit Layers [GAUL] and legacy Natural Earth datasets) frequently enforce an external northern boundary that terminates along the 1972 Line of Control at approximately $33.17^\circ\text{N}$. 

A pre-flight boundary clip test confirmed that utilizing FAO GAUL or default GEE country boundaries resulted in the complete omission of the northern districts of Jammu & Kashmir and the entirety of the Union Territory of Ladakh north of $33.17^\circ\text{N}$. This represented a territorial truncation of approximately $3.91^\circ$ of latitude ($\sim 435\text{ km}$ north-to-south), excluding critical high-altitude cryospheric basins and national meteorological transects.

To ensure territorial and constitutional integrity, the project discarded all external administrative shapefiles and implemented the official sovereign boundary established by the Survey of India (`01_raw_data/boundaries/Country/india-soi.geojson`). Geometric evaluation using [`02_boundary_and_resolution_audit.py`](file:///d:/Projects/Methane_India_Sentinel5P_ResearchPaper/03_scripts/00_data_validation/02_boundary_and_resolution_audit.py) demonstrated that the Survey of India boundary extends from $6.7560^\circ\text{N}$ to $37.0783^\circ\text{N}$ in latitude and $68.1862^\circ\text{E}$ to $97.4153^\circ\text{E}$ in longitude. Incorporating this certified geometry eliminated all territorial truncation, providing full sovereign coverage up to $37.08^\circ\text{N}$ at the Siachen Muztagh and Karakoram ranges.

## 1.3 Resolution Harmonization and the Single Certified Target Grid

A critical requirement established during pipeline auditing was resolving an internal contradiction between the nadir instrument footprint of TROPOMI and the actual raster grid spacing of exported GeoTIFFs:
1. **Sentinel-5P Satellite Exports ($CH_4, NO_2, CO$):**  
   While the physical TROPOMI instrument footprint is approximately $5.5\text{ km} \times 3.5\text{ km}$ at nadir, Google Earth Engine exports Level 3 binned products on a regular latitude-longitude grid. Rasterio metadata auditing confirmed that all satellite GeoTIFFs were exported at a native grid spacing of $0.009998^\circ \times 0.009998^\circ$ ($\sim 1.11\text{ km}$ at the equator), yielding arrays of dimension $3101\text{ rows} \times 2951\text{ columns}$.
2. **ERA5-Land Meteorology Exports:**  
   The native numerical resolution of the ECMWF ERA5-Land model is $0.1^\circ \times 0.1^\circ$ ($\sim 11.13\text{ km}$). The raw meteorological exports possessed array dimensions of $311\text{ rows} \times 296\text{ columns}$.

To prevent mismatched pixel geometries during pixel-wise regression, co-pollutant attribution, and machine learning modeling, a single harmonized target grid was established:
- **Spatial Reference System:** Geodetic coordinate reference system `EPSG:4326` (WGS 84).
- **Target Sovereign Bounding Box:** $[68.10^\circ\text{E}, 6.70^\circ\text{N}, 97.40^\circ\text{E}, 37.08^\circ\text{N}]$.
- **Target Array Dimensions:** $3034\text{ rows} \times 2925\text{ columns}$ at $0.0100067^\circ \times 0.0099901^\circ$ pixel resolution ($\sim 1.11\text{ km}$).

**Methodological Rationale for Local Resampling:**  
Rather than requesting Google Earth Engine to interpolate ERA5-Land up to $0.01^\circ$ prior to export (which would have expanded raw meteorological file sizes 100-fold from $\sim 8\text{ MB}$ to $\sim 800\text{ MB}$ per seasonal file across the 24-season archive), ERA5-Land was preserved at its native $0.1^\circ$ grid in raw storage. Resampling to the certified $0.01^\circ$ target grid was implemented locally within Stage 2 preprocessing using deterministic bilinear interpolation (`rasterio.enums.Resampling.bilinear`), ensuring that satellite rasters and reanalysis grids achieved mathematically identical coordinate transforms ($10^{-8}$ degree precision) while preserving storage efficiency.
