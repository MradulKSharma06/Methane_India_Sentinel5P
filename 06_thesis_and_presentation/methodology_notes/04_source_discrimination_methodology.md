# Methodological Note 04: Sectoral Source Discrimination via Multi-Pollutant Enhancement Ratios and Reduced Major Axis Regression

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.5: Co-Pollutant Multi-Tracer Attribution Modeling)  
**Status:** ✅ Validated Method with Expanded Multi-Sector Discrimination Matrix (Including Landfill Signature)  

---

## 1. Mathematical Formulation

### 1.1 Reduced Major Axis (RMA) Orthogonal Regression
When evaluating co-emitted atmospheric species (e.g., regressing $\Delta \text{CH}_4$ against $\Delta \text{NO}_2$ or $\Delta \text{CO}$), standard Ordinary Least Squares (OLS) regression is mathematically invalid because it assumes the independent predictor $X$ is measured without error. In satellite remote sensing, both the dependent and independent variables are retrieved quantities with independent observational noise and retrieval uncertainties.

To prevent attenuation bias in the slope, we implement **Reduced Major Axis (RMA) regression** (also termed Geometric Mean Functional Relationship), which minimizes the sum of triangular areas formed by vertical and horizontal distances from data points to the regression line:

$$y_i = \alpha_{\text{RMA}} + \beta_{\text{RMA}} x_i + \varepsilon_i$$

$$\beta_{\text{RMA}} = \text{sgn}(r_{xy}) \frac{\sigma_y}{\sigma_x} = \text{sgn}(r_{xy}) \sqrt{\frac{\sum_{i=1}^n (y_i - \bar{y})^2}{\sum_{i=1}^n (x_i - \bar{x})^2}}$$

$$\alpha_{\text{RMA}} = \bar{y} - \beta_{\text{RMA}} \bar{x}$$

where $r_{xy}$ is the Pearson correlation coefficient between species $x$ and $y$, and $\sigma_x, \sigma_y$ are the respective sample standard deviations.

### 1.2 Co-Pollutant Enhancement Ratios ($\text{ER}$)
The slope of the RMA regression across an emission plume represents the molar **Enhancement Ratio ($\text{ER}$)**:

$$\text{ER}_{\text{CH}_4 / \text{NO}_2} = \frac{\Delta \text{CH}_4}{\Delta \text{NO}_2} \quad \left[ \frac{\text{ppb}}{\mu\text{mol/m}^2} \right], \qquad \text{ER}_{\text{CH}_4 / \text{CO}} = \frac{\Delta \text{CH}_4}{\Delta \text{CO}} \quad \left[ \frac{\text{ppb}}{\text{mmol/m}^2} \right]$$

where $\Delta \text{CH}_4, \Delta \text{NO}_2, \Delta \text{CO}$ represent localized column density enhancements relative to regional background air.

---

## 2. Sectoral Discrimination Matrix

Atmospheric chemical sources produce unique stoichiometric ratios depending on whether methane release involves high-temperature combustion, smoldering biomass, anaerobic microbial degradation, or uncombusted geological venting.

| Sector / Source Category | $\text{ER}_{\text{CH}_4 / \text{NO}_2}$ Signature | $\text{ER}_{\text{CH}_4 / \text{CO}}$ Signature | Dominant Physical & Chemical Mechanism | Representative Indian Hotspots |
| :--- | :---: | :---: | :--- | :--- |
| **Paddy Rice & Livestock** | $\to \infty$ (Extremely High) | Extremely High | Pure microbial methanogenesis and enteric fermentation; zero combustion $\text{NO}_x$ or $\text{CO}$. | Indo-Gangetic Plain (UP, Bihar, West Bengal); Godavari-Krishna Basin |
| **Coal Mining & Basin Venting** | Very High | High | Fugitive uncombusted coalbed methane venting; low localized $\text{NO}_x$ (limited to mine machinery). | Damodar Valley (Jharia, Raniganj); Korba, Singrauli |
| **Municipal Solid Waste (Landfills)** | **Very High (near-zero $\text{NO}_2$)** | **High** | Anaerobic organic decomposition in unmanaged open dumps; co-located with urban perimeter. | Ghazipur, Bhalswa (Delhi); Deonar (Mumbai); Pirana (Ahmedabad) |
| **Biomass & Crop Residue Fires** | Low to Moderate | Low ($\approx 0.06\text{--}0.12$) | Incomplete open-field combustion generates high carbon monoxide ($\text{CO}$) and moderate $\text{NO}_x$. | Punjab, Haryana (Oct–Nov post-monsoon residue burning) |
| **Urban & Thermal Power Plants** | Very Low ($< 1.0$) | Low | High-temperature fossil fuel combustion generates intense thermal $\text{NO}_x$ with minimal unburnt $\text{CH}_4$. | Singrauli / NTPC thermal clusters; National Capital Region (NCR) |

---

## 3. Scientific Rationale for the Indian Context

India possesses one of the world's most geographically intermingled emission environments:
1. In the **Indo-Gangetic Plain**, massive livestock populations (enteric methane) and flood-irrigated paddy rice co-exist alongside dense brick-kiln clusters, heavy vehicular corridors (National Highway 19), and biomass cooking.
2. In the **Eastern Coal Belt (Jharkhand, West Bengal, Odisha)**, open-cast coal mines directly neighbor intensive agricultural fields and coal-fired thermal power stations.

Evaluating methane enhancements in isolation cannot determine whether a plume over Dhanbad or Asansol is caused by coal seam degassing, nearby thermal power combustion, or rural cattle herds. By evaluating the joint stoichiometric ratio $\Delta \text{CH}_4 / \Delta \text{NO}_2$ and $\Delta \text{CH}_4 / \Delta \text{CO}$ using RMA regression, we mathematically distinguish between combustion-related and non-combustion sources.

---

## 4. Methodological Note: The Landfill Diagnostic Class

In standard global atmospheric models, municipal solid waste (MSW) is frequently lumped together with wastewater or enteric livestock emissions as generic "biogenic" methane. 

In this thesis, **open municipal landfills are treated as an explicit, distinct diagnostic class**:
* Like agricultural biogenic sources, landfills generate negligible thermal $\text{NO}_x$ ($\text{ER}_{\text{CH}_4 / \text{NO}_2} \to \infty$).
* However, landfills are geographically constrained point-source super-emitters co-located with urban population centroids (rather than dispersed rural pastures or flooded seasonal paddies) and exhibit sustained year-round emissions largely independent of monsoon crop cycles.

---

## 5. Key References

1. **Silva, S. J., et al. (2013).** *Methane emissions from the Kings Park Landfill in Long Island, NY, determined using a mobile greenhouse gas laboratory and downwind plume mapping.* Geophysical Research Letters, 40(20), 5521–5526.
2. **Plant, G., et al. (2019).** *Large fugitive methane emissions from urban centers along the U.S. East Coast.* Geophysical Research Letters, 46(14), 8500–8507. https://doi.org/10.1029/2019GL082635
3. **Varon, D. J., et al. (2019).** *Satellite detection of a large methane blowout from a gas well in Ohio.* Atmospheric Measurement Techniques, 12(11), 6273–6281. https://doi.org/10.5194/amt-12-6273-2019

---

## 6. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/03_attribution/`.*

* **Table 3.5.1:** Empirical RMA Slopes ($\beta_{\text{RMA}}$), Pearson Correlation ($r$), and Sectoral Classification for the Top 15 Indian Methane Hotspots.
* **Figure 3.5.1:** Co-Pollutant Scatter Plots ($\Delta \text{CH}_4$ vs. $\Delta \text{NO}_2$ and $\Delta \text{CH}_4$ vs. $\Delta \text{CO}$) for Contrasting Sectors: Coalfield (Jharia), Agricultural (Punjab), and Landfill (Ghazipur).
* **Figure 3.5.2:** National Spatial Distribution of $\text{ER}_{\text{CH}_4 / \text{NO}_2}$ Enhancement Ratios across India.
