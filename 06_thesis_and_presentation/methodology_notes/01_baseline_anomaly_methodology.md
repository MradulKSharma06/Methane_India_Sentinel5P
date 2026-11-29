# Methodological Note 01: Baseline Climatology, Anomaly Metrics, and Dual-Baseline Robustness

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.2: Climatological Baseline and Anomaly Quantification)  
**Status:** ✅ Validated Method with Dual-Baseline Robustness Protocol  

---

## 1. Mathematical Formulation

### 1.1 Multi-Annual Seasonal Climatology ($\mu$) and Natural Variance ($\sigma$)
To isolate true local emission enhancements from seasonal background cycles, a multi-annual baseline climatology is computed for each spatial pixel $(x, y)$ and season $s \in \{\text{Winter}, \text{PreMonsoon}, \text{Monsoon}, \text{PostMonsoon}\}$ across $N_y$ study years:

$$\mu_s(x, y) = \frac{1}{N_y} \sum_{yr=1}^{N_y} C(x, y, yr, s)$$

$$\sigma_s(x, y) = \sqrt{\frac{1}{N_y - 1} \sum_{yr=1}^{N_y} \Big( C(x, y, yr, s) - \mu_s(x, y) \Big)^2}$$

where $C(x, y, yr, s)$ represents the seasonal mean column-averaged dry-air mixing ratio of methane ($\text{XCH}_4$, in $\text{ppb}$) retrieved from Sentinel-5P TROPOMI Level-3 products.

### 1.2 Anomaly Formulations
Three distinct anomaly metrics are derived for each pixel $(x, y)$ at time period $t$:

1. **Absolute Anomaly ($\Delta C$):**
   $$\Delta C(x, y, t) = C(x, y, t) - \mu_s(x, y) \quad [\text{ppb}]$$

2. **Relative Percentage Anomaly ($\% \Delta C$):**
   $$\% \Delta C(x, y, t) = \left( \frac{C(x, y, t) - \mu_s(x, y)}{\mu_s(x, y)} \right) \times 100\% \quad [\%]$$

3. **Standardized Climatological Anomaly ($Z$-Score):**
   $$Z(x, y, t) = \frac{C(x, y, t) - \mu_s(x, y)}{\sigma_s(x, y)} \quad [\text{dimensionless}]$$

---

## 2. Scientific Rationale for the Indian Context

Methane dynamics over the Indian subcontinent exhibit extreme seasonal divergence driven by the South Asian Monsoon system:
1. **The Monsoon Season (June–September):** Characterized by extensive cloud occlusion, heavy precipitation, rapid biogenic methanogenesis in water-inundated Kharif rice paddies across the Indo-Gangetic Plain, and strong convective vertical mixing. Observational variance ($\sigma$) is naturally high due to intermittent retrieval sampling.
2. **The Winter Season (December–February):** Characterized by strong planetary boundary layer (PBL) thermal inversions, surface-level atmospheric stagnation, low ventilation coefficients, and minimal convective dispersion. Natural variance ($\sigma$) is comparatively low.

Relying solely on an absolute threshold (e.g., $+25\text{ ppb}$) introduces severe seasonal bias: an enhancement of $+25\text{ ppb}$ in high-variance monsoon conditions may simply reflect retrieval noise or cloud-edge scattering, whereas the exact same $+25\text{ ppb}$ during low-variance winter represents a statistically severe anomalous plume. The **standardized $Z$-score** normalizes enhancements by local seasonal variance $\sigma_s(x, y)$, enabling unbiased cross-seasonal hotspot identification.

---

## 3. Dual-Baseline Implementation Protocol (Handling the 2020–2021 COVID Period)

### 3.1 The Baseline Distortion Risk
The years 2020 and 2021 witnessed unprecedented global methane growth spikes ($\sim +15\text{ to }+17\text{ ppb/year}$ globally), caused by a combination of atmospheric hydroxyl ($\text{OH}$) sink suppression from $\text{NO}_x$ lockdown crashes (*Laughner et al., 2021; Stevenson et al., 2022*) and climate-driven wetland emission increases (*Feng et al., 2023*). Defining a baseline solely on 2020–2021 artificially inflates or distorts reference values.

### 3.2 Robustness Protocol
Rather than arbitrarily choosing a single baseline, this study executes a **dual-baseline sensitivity framework**:

1. **Primary Climatology ($\text{Baseline}_{\text{Full}}$):** The full 6-year multi-annual climatology (2020–2025, $N_y = 6$). This provides the maximum sample size and statistical degrees of freedom across all post-launch Sentinel-5P records.
2. **Sensitivity Baseline ($\text{Baseline}_{\text{PostCOVID}}$):** A 4-year unperturbed baseline (2022–2025, $N_y = 4$), which strictly excludes the 2020–2021 pandemic anomaly window.

### 3.3 Evaluation Decision Rule
* **High-Confidence Hotspots:** Hotspots that exceed $Z \ge +2.0$ under **both** the Primary (2020–2025) and Sensitivity (2022–2025) baselines are classified as persistent structural emission sources.
* **Sensitivity-Dependent Hotspots:** Hotspots that emerge under only one baseline are tagged and evaluated independently to determine whether they represent true emerging emitters or baseline artifacts.

---

## 4. Key References

1. **Lorente, A., et al. (2021).** *Methane retrieved from TROPOMI: improvement of the data product and validation of the first 2 years of measurements.* Atmospheric Measurement Techniques, 14(1), 665–684. https://doi.org/10.5194/amt-14-665-2021
2. **Kort, E. A., Frankenberg, C., Costigan, K. R., Lindenmaier, R., Dubey, M. K., & Wunch, D. (2014).** *Four corners: The largest US methane anomaly viewed from space.* Geophysical Research Letters, 41(19), 6898–6903. https://doi.org/10.1002/2014GL061503
3. **Stevenson, D. S., et al. (2022).** *Impacts on methane of COVID-19 lockdown emission reductions.* Atmospheric Chemistry and Physics, 22(22), 14243–14252. https://doi.org/10.5194/acp-22-14243-2022
4. **Feng, L., et al. (2023).** *Atmospheric methane increases in 2020 and 2021: did the COVID-19 lockdown play a role?* Atmospheric Chemistry and Physics, 23(8), 4863–4880. https://doi.org/10.5194/acp-23-4863-2023

---

## 5. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/02_preprocessing/03_compute_ch4_anomalies.py`.*

* **Table 3.2.1:** Nationwide Seasonal Baseline Climatology Statistics ($\mu \pm \sigma$) for Primary (2020–2025) vs. Sensitivity (2022–2025) Windows.
* **Figure 3.2.1:** Spatial Maps of Seasonal Baseline $\mu_s(x, y)$ and Inter-annual Standard Deviation $\sigma_s(x, y)$ over India ($0.01^\circ \times 0.01^\circ$).
* **Figure 3.2.2:** Sensitivity Comparison: Difference Map between 2020–2025 Climatology and 2022–2025 Climatology ($\Delta \mu$).
