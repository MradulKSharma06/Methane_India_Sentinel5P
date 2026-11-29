# Literature Synthesis & Research Gap Matrix

This document summarizes the 18 priority literature studies foundational to the **Methane Over India (2020–2025)** research investigation, linking specific findings to project methodology.

---

## 1. Literature Analysis Table

| Citation Key | Author & Year | Focus & Sensor | Core Contribution | Direct Relevance to Indian Context |
|:---|:---|:---|:---|:---|
| `mathew_leveraging_2026` | Mathew et al. (2026) | TROPOMI + WRF-GHG (India) | Reported Indian anthropogenic CH4 at 21.9–24.9 Tg/yr; EDGAR overestimates by 13–24%. | Provides benchmark national emissions range; underscores need for sector-specific validation. |
| `zheng_methane_2026` | Zheng et al. (2026) | Daily satellite + STILT (Shanxi, China) | Revealed terrain-transport bias: coal basins underestimated by 37%, downwind crops inflated by 59%. | Direct analogue for testing Jharia coal basin vs. downwind Gangetic agricultural plain. |
| `deepshikha_regional_2025` | Deepshikha et al. (2025) | S5P TROPOMI (India/China/USA) | Quantified methane spatial gradients over coal mining and oil/gas extraction fields. | Benchmark spatial gradients for Damodar Valley and Son Valley coalfields. |
| `siddiqui_detecting_2024` | Siddiqui et al. (2024) | EMIT + S5P TROPOMI (India) | Detected point-source plumes from coal mines and waste landfills across India. | Establishes spatial locations of verified ultra-emitters for hotspot attribution. |
| `suthar_analyzing_2024` | Suthar et al. (2024) | S5P TROPOMI (Indian Cities) | Analyzed urban methane enhancements across 5 major Indian metropolitan areas. | Calibrates urban background thresholds and landfill attribution criteria. |
| `liu_recent_2026` | Liu et al. (2026) | Systematic Review (Global) | Comprehensive review of TROPOMI retrieval physics, filtering methods, and plume tracking. | Informs algorithm selection, quality filtering standards, and uncertainty quantification. |
| `balasus_blended_2023` | Balasus et al. (2023) | TROPOMI + GOSAT Blended Product | Trained ML model on GOSAT to correct TROPOMI albedo and across-track striping biases. | Reference method for secondary cross-sensor validation and striping artifact mitigation. |
| `dubey_comparing_2023` | Dubey et al. (2023) | Satellite vs. Inventory (Canada) | Rigorous framework for reconciling top-down satellite observations with bottom-up inventories. | Template for sector-disaggregated comparison against EDGAR v8.0 IPCC categories. |
| `song_spatial_2023` | Song et al. (2023) | GOSAT + TROPOMI (Monsoon Asia) | Mapped regional growth rate (+8.4 ppb/yr) and identified urban/agricultural hotspots. | Establishes regional baseline growth rates and monsoon cloud-gap challenges. |
| `tundam_remote_2026` | Tundam et al. (2026) | GOSAT + TROPOMI (Thailand Rice) | Documented seasonal peak during wet-season continuous flooding; climate anomaly links. | Guides interpretation of Kharif rice seasonal methane pulses across Eastern India. |
| `de_gouw_daily_2020` | De Gouw et al. (2020) | TROPOMI CH4 + NO2 (USA) | Demonstrated CH4:NO2 ratios quantitatively isolate fossil fuel production from biogenic sources. | Foundational technique for our co-pollutant attribution module (Step 7). |
| `sha_validation_2021` | Sha et al. (2021) | TROPOMI vs. TCCON & NDACC | Demonstrated bias-corrected TROPOMI CH4 has -0.26% bias; CO has ~2.45% bias. | Quantifies satellite retrieval uncertainty for our ground-truth validation chapter. |
| `qu_global_2021` | Qu et al. (2021) | TROPOMI + GOSAT Inversion | Noted large inversion artifacts over Asian rice basins due to seasonal cloudiness. | Mandates strict quantitative reporting of seasonal data density (Monsoon gap). |
| `lorente_methane_2021` | Lorente et al. (2021) | S5P RemoTeC Algorithm | Updated surface albedo correction and validated against TCCON (-3.4 ± 5.6 ppb). | Supports our strict adherence to bias-corrected XCH4 band with `qa_value >= 0.5`. |
| `hari_then_2022` | Hari et al. (2022) | TROPOMI over India | Analyzed atmospheric methane behavior over India during COVID-19 lockdown anomalies. | Informs our 2020 baseline analysis, separating industrial slowdown from agricultural background. |
| `maasakkers_using_2022` | Maasakkers et al. (2022) | TROPOMI + Wind-Rotation (Global/India) | Pioneered TROPOMI wind-rotation pinpointing; identified Ghazipur (Delhi) and Kanjurmarg (Mumbai) as super-emitters (1.4–2.6x higher than inventories). | Direct methodological template for sub-pixel landfill source pinpointing and EDGAR 6A validation. |
| `dogniaux_global_2025` | Dogniaux et al. (2025) | High-Res Satellite Survey (Global/Nature) | Surveyed 151 global waste sites; demonstrated lack of correlation between satellite fluxes and bottom-up models, distinguishing open dumps from managed landfills. | Framework for interpreting massive emission divergence at Indian unmanaged open dumpsites. |
| `stein_noaa_2015` | Stein et al. (2015) | NOAA HYSPLIT Model Description | Foundational description of the HYSPLIT atmospheric transport and dispersion modeling system; kinematic backward trajectory integration, receptor modeling framework. | Core transport engine for 72-hour backward trajectories, PSCF/CWT receptor statistics, and the Jharia terrain-transport bias test [H1]. |

---

## 2. Critical Research Gaps Addressed by This Work

1. **Absence of National In-Situ Monitoring Network:**
   India possesses zero continuous operational ground-based FTIR/TCCON stations for methane. This project establishes a multi-sensor cross-validation framework combining satellite retrievals with nearest boundary TCCON stations and GOSAT cross-checks.

2. **Terrain-Transport Bias at Indian Coal Basins:**
   While Zheng et al. (2026) revealed that complex topography displaces coal-mine methane plumes over agricultural basins in China, this hypothesis has **never been tested in India**. We specifically examine the Jharia coalfield situated in the Chota Nagpur Plateau and its interaction with the adjacent downwind Gangetic plain.

3. **Unresolved Top-Down vs. Bottom-Up Sectoral Divergence:**
   Previous studies report national divergence between EDGAR and satellite inversions (e.g., Mathew et al., 2026), but fail to isolate which specific IPCC sectors (1B1 coal vs. 4C rice vs. 4A livestock vs. 6A waste) drive the mismatch. We perform a spatialized, sector-by-sector attribution.

4. **Under-utilization of Trajectory Statistics (PSCF/CWT):**
   HYSPLIT trajectory statistics are widely applied for Indian aerosol/PM2.5 research, but remain largely unexploited for attributing satellite-observed methane hotspots back to upstream source origins.

5. **Unaccounted Municipal Waste & Landfill Super-Emitters:**
   While recent global satellite surveys (Dogniaux et al., 2025; Maasakkers et al., 2022) identify major Indian landfills (Ghazipur, Kanjurmarg, Jawaharnagar) as top global point sources, national models frequently underestimate emissions by $1.4 - 2.6\times$ and risk conflating biogenic dumpsite plumes with urban combustion. We deploy co-pollutant discrimination ($\Delta XCH_4 / \Delta NO_2 \gg 1$) and ERA5 wind-rotation to isolate dumpsite plumes across major Indian metropolitan areas.
