# Addendum: Landfill Methane Data — Methane Over India Project

**Purpose:** Standalone reference addition covering landfill and solid waste-sector methane ($CH_4$) data — scientific rationale, auxiliary sources, known major dumpsite facilities, reproducible processing workflows, and literature reading — to be integrated into the main project framework or consulted independently.

---

## 1. Why This Matters

Landfills and unmanaged open solid-waste disposal sites are among the largest anthropogenic point-source contributors of atmospheric methane globally and across India:

- **Global Super-Emitters in India:** A 2025 Carbon Mapper / UCLA Stop Methane Project analysis identified two Indian landfill sites (**Jawaharnagar in Hyderabad/Secunderabad** and **Mumbai**) among the world's **top-25 largest methane-emitting landfill facilities in 2025**.
- **Satellite Detection Precedent:** A landmark 2022 *Science Advances* study by Maasakkers et al. demonstrated high-resolution TROPOMI point-source hotspot detection coupled with wind-rotation source pinpointing specifically over the **Ghazipur (Delhi)** and **Kanjurmarg (Mumbai)** dumpsites.
- **Source-Discrimination Co-Pollutant Signature:**
  Unlike combustion sources (coal-fired power generation, industrial boilers, vehicular traffic, crop-residue open burning), landfill and solid waste anaerobic degradation is heavily $CH_4$-dominant with **low to near-zero co-emitted nitrogen dioxide ($NO_2$)**:
  $$\text{Landfill / Biogenic Waste Signature:} \quad \left[\frac{\Delta XCH_4}{\Delta NO_2} \gg 1\right] \quad \text{with} \quad \Delta NO_2 \approx 0$$
  A satellite hotspot exhibiting strongly elevated $XCH_4$ but baseline $NO_2$, co-located with a designated municipal dumping ground, establishes a conclusive landfill attribution signature distinct from fossil-fuel combustion or thermal industrial sources.

---

## 2. Data Sources & Provenance

| Source | Target Observation / Layer | Access Mechanism | Pipeline Role |
|---|---|---|---|
| **OpenStreetMap (OSM)** | Broad geographic polygon/point coverage of named dumping grounds via `landuse=landfill` tag | Free via Overpass API (`overpass-api.de`) | National preliminary screening layer across all states and union territories |
| **Wikipedia & Media Catalogs** | Curated catalog of major municipal solid waste (MSW) dumpsites in Indian metros | Free, manual synthesis & verification | Groundwork for facility-scale tracking |
| **VIIRS Nighttime Lights / Thermal** | DNB radiance & thermal anomaly detection for active dumping/biomining operations | Google Earth Engine (`NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG`) | Activity confirmation & nighttime combustion/smoldering detection |
| **Maasakkers et al. (2022)** | Published emission rates ($1.4 - 2.6\times$ inventory underestimation) & precise coordinates | *Science Advances*, DOI: `10.1126/sciadv.abn9683` | Ground truth emission rates & wind-rotation algorithm specification |
| **Carbon Mapper / UCLA Stop Methane (2025)** | Plume-level emission flux rates and facility attributions | Public Report / Open Data Portal | Benchmarking top-25 global emitters in Hyderabad & Mumbai |
| **GHGSat & EMIT Observations** | High-resolution ($<50\text{ m}$) facility plume imaging | Literature citations (commercial data / EMIT open portal) | Validation of localized sub-pixel venting within TROPOMI footprints |

> [!IMPORTANT]
> **No single centralized bulk dataset exists** for Indian landfills and dumpsites. Unlike national boundary shapefiles or global coal-mine registries, this auxiliary layer requires curated compilation, satellite imagery cross-verification (Google Earth / Sentinel-2 RGB), and systematic validation.

---

## 3. Known Major Landfill Sites in India

India hosts an estimated 3,000+ unmanaged municipal dumpsites nationally according to Central Pollution Control Board (CPCB) and media inventories. The 12 primary facilities detailed below represent literature-confirmed super-emitters and metropolitan mega-dumpsites:

| City | Landfill / Dumpsite | State | Latitude (°N) | Longitude (°E) | Municipal Operator | Design/Receipt Capacity | Status & Scientific Context |
|---|---|---|:---:|:---:|---|:---:|---|
| **Delhi** | Ghazipur | NCT of Delhi | `28.6235` | `77.3284` | MCD (East) | ~2,500–3,000 TPD | Confirmed super-emitter (Maasakkers et al. 2022); >14 Mt legacy waste; recurring subsurface fires |
| **Delhi** | Bhalswa | NCT of Delhi | `28.7408` | `77.1541` | MCD (North) | ~2,000–2,500 TPD | MCD-operated; overfilled since 2006; prominent northern Delhi emission plume |
| **Delhi** | Okhla | NCT of Delhi | `28.5126` | `77.2796` | MCD (South) | ~1,500–2,000 TPD | Active dumpsite since 1996; waste-to-energy plant co-located |
| **Mumbai** | Kanjurmarg | Maharashtra | `19.1368` | `72.9465` | BMC (MCGM) | ~5,500 TPD | Confirmed super-emitter (Maasakkers et al. 2022); engineered bioreactor landfill cells |
| **Mumbai** | Deonar | Maharashtra | `19.0601` | `72.9168` | BMC (MCGM) | ~1,000–2,000 TPD | India's oldest dumpsite (operational since 1927); identified in Carbon Mapper / UCLA 2025 |
| **Mumbai** | Mulund | Maharashtra | `19.1678` | `72.9642` | BMC (MCGM) | Remediation | Closed to fresh dumping in 2018; active biomining and methane off-gassing |
| **Hyderabad** | Jawaharnagar | Telangana | `17.5147` | `78.5837` | GHMC / Re Sustainability | ~6,000–7,000 TPD | Top-25 global super-emitter in 2025 (Carbon Mapper / UCLA Stop Methane Project) |
| **Kolkata** | Dhapa | West Bengal | `22.5484` | `88.4239` | KMC | ~4,000–4,500 TPD | Major dumpsite operating since 1980s adjacent to East Kolkata Wetlands |
| **Chennai** | Kodungaiyur | Tamil Nadu | `13.1389` | `80.2662` | Greater Chennai Corp | ~2,500 TPD | Unsegregated open dumping since 1980s serving North Chennai |
| **Ahmedabad** | Pirana | Gujarat | `22.9818` | `72.5714` | AMC | ~4,000 TPD | Operating since 1980; 80+ acre mound with ongoing bio-remediation |
| **Bengaluru** | Mavallipura | Karnataka | `13.1255` | `77.5348` | BBMP / Ramky | ~1,000 TPD | High-profile unscientific landfill; periodic remediation and leachate off-gassing |
| **Kochi** | Brahmapuram | Kerala | `9.9886` | `76.3687` | Kochi Corporation | ~300–400 TPD | Solid waste treatment plant & open dumpsite; subject of major March 2023 smoldering event |

---

## 4. Repository File Structure

The landfill auxiliary assets reside under `01_raw_data/auxiliary/landfills/`:

```
01_raw_data/
+-- auxiliary/
    +-- landfills/
        +-- india_landfill_sites.csv     (Hand-verified catalog: name, city, state, lat, lon, operator, capacity, references)
        +-- osm_landfill_extract.geojson (National OSM extract: landuse=landfill across all India)
        +-- README.md                    (Directory documentation)
        +-- folder_description.txt       (ASCII architecture manifest)
```

### Column Specifications for `india_landfill_sites.csv`:
- `site_name`: Standardized English name of the facility
- `city`: Host metropolitan municipality
- `state`: State or Union Territory
- `latitude`: WGS84 decimal latitude (6 decimal places)
- `longitude`: WGS84 decimal longitude (6 decimal places)
- `operator`: Municipal authority or concessionaire
- `capacity_tpd`: Waste intake capacity or legacy volume in metric tonnes per day ($TPD$)
- `source_reference`: Primary peer-reviewed or regulatory publication confirming site
- `coordinate_confidence`: Verification grade (`High` for satellite imagery + literature confirmed)

---

## 5. Processing & Attribution Methodology

The project integrates landfill methane analysis across six sequential computational steps:

```mermaid
flowchart TD
    A["1. Verified Major Sites & OSM Ingestion"] --> B["2. Spatial Overlay on S5P XCH4 Anomalies"]
    B --> C["3. Multi-Pollutant Discrimination (CH4 vs NO2)"]
    C --> D["4. ERA5 Wind-Rotation Source Pinpointing"]
    D --> E["5. EDGAR IPCC 6A Inventory Benchmarking"]
    E --> F["6. Facility-Scale Plume & Flux Attribution"]
```

1. **Compile and Hand-Verify Facility Coordinates:**
   Cross-check all coordinates against high-resolution optical satellite imagery (Sentinel-2 and Google Earth) and administrative records prior to spatial operations.
2. **National Screening via OpenStreetMap:**
   Ingest `osm_landfill_extract.geojson` using Overpass API queries (`node`, `way`, `relation` with `["landuse"="landfill"]`) for country-wide hotspot cross-referencing beyond Tier-1 cities.
3. **Overlay Against S5P $XCH_4$ Anomaly Layers:**
   Execute point-in-polygon and buffer-distance ($r \le 10\text{ km}$) extractions against the 2-sigma seasonal methane anomaly layers (`02_processed_data/anomalies/`).
4. **Compute $CH_4\text{-high} / NO_2\text{-low}$ Co-Location Metric:**
   Filter Candidate Hotspot $k$:
   $$\text{Landfill Score}(k) = \frac{Z_{CH4}(k)}{\max(Z_{NO2}(k), 0.1)}$$
   Where $Z$ represents the standardized spatial z-score relative to the regional background. Landfills exhibit $Z_{CH4} \ge +2.0$ with $Z_{NO2} \le +0.5$.
5. **Apply Wind-Rotation Source Pinpointing (Maasakkers et al. Method):**
   Rotate daily TROPOMI $XCH_4$ enhancement pixels around candidate dumpsite coordinates according to the local ERA5 10m wind direction vector $(\theta = \text{atan2}(v10, u10))$:
   $$x' = x \cos \theta + y \sin \theta, \quad y' = -x \sin \theta + y \cos \theta$$
   Averaging rotated fields creates an aligned downwind plume stack, isolating the emission source to within $\pm 2\text{ km}$ independent of raw pixel distortion.
6. **Reconcile Against EDGAR v8.0 Sector 6A (Solid Waste):**
   Compare top-down satellite-inferred facility fluxes with EDGAR IPCC Sector 6A (Solid waste disposal on land) to evaluate whether the documented $1.4 - 2.6\times$ inventory underestimation holds across Indian urban centers.

---

## 6. Priority Literature & Readings

| Citation Key | Publication & Authors | DOI | Core Methodological Contribution |
|---|---|---|---|
| `maasakkers_using_2022` | **Maasakkers, J. D. et al. (2022)** — *Using satellites to uncover large methane emissions from landfills*, Science Advances, 8(32), eabn9683. | `10.1126/sciadv.abn9683` | Foundational wind-rotation source-pinpointing method; explicitly documents Ghazipur (Delhi) and Kanjurmarg (Mumbai) emissions ($1.4–2.6\times$ higher than inventories). |
| `dogniaux_global_2025` | **Dogniaux, M., Maasakkers, J. D. et al. (2025)** — *Global satellite survey reveals uncertainty in landfill methane emissions*, Nature, 647, 397–402. | `10.1038/s41586-025-09683-8` | Survey of 151 global waste sites; contrasts unmanaged open dumpsites vs. engineered landfills; demonstrates lack of correlation between bottom-up models and satellite observations. |

### Reading Notes & Application:
- **Maasakkers et al. (2022) [Methods & Materials]:** Essential reading for implementing the wind-rotation code (`03_scripts/03_attribution/`). Uses ERA5 wind vectors at 10m / planetary boundary layer height to rotate overpass scenes into a single coordinate system.
- **Dogniaux et al. (2025) [Nature]:** Critical for framing thesis chapters 1 and 4. Most Indian sites (Bhalswa, Deonar, Pirana) are unmanaged open dumps exhibiting heterogeneous surface methane emission rates drastically divergent from standard IPCC Tier-1 first-order decay models.
