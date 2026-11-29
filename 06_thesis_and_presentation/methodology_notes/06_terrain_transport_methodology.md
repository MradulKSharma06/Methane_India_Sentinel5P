# Methodological Note 06: Atmospheric Transport, Terrain-Topography Retrieval Biases, and Trajectory Modeling

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.7: Transport Disentanglement, Topographic Effects, and HYSPLIT Modeling)  
**Status:** ❌ Critical Methodological Corrections Documented and Implemented  

---

## 1. Topographic Elevation and Satellite Retrievals: Correction & Clarification

### 1.1 The Erroneous "Pressure Normalization" Hypothesis
It is occasionally proposed in preliminary remote sensing workflows to "correct" column methane for surface elevation by multiplying the column-averaged mixing ratio by surface pressure:

$$\text{XCH}_4^{\text{erroneous}} = \text{XCH}_4 \times \left( \frac{P_{\text{surf}}}{P_0} \right) \quad \text{[INCORRECT — DO NOT IMPLEMENT]}$$

### 1.2 Physical Rationale for Dropping the Pressure Formula
In satellite spectroscopy, the Level-2/Level-3 data product is reported as $\text{XCH}_4$, defined rigorously as the **dry-air column-averaged mole fraction**:

$$\text{XCH}_4 = \frac{\text{VCD}_{\text{CH}_4}}{\text{VCD}_{\text{dry\_air}}} = \frac{\int_0^{\infty} n_{\text{CH}_4}(z) \, dz}{\int_0^{\infty} n_{\text{dry\_air}}(z) \, dz} \approx \frac{\text{VCD}_{\text{CH}_4}}{\left( \frac{P_{\text{surf}} - P_{\text{top}}}{g \cdot m_{\text{dry\_air}}} \right)}$$

* **Why the formula is invalid:** The entire physical purpose of dividing the vertical column density ($\text{VCD}$) of methane by the vertical column density of dry air ($\text{VCD}_{\text{dry\_air}}$) is that **the ratio inherently cancels out surface pressure and topographical elevation variations**.
* Multiplying $\text{XCH}_4$ by an additional surface pressure factor $(P_{\text{surf}} / P_0)$ does not remove a terrain artifact; it **re-introduces an artificial elevation bias** that the retrieval algorithm was specifically formulated to eliminate.

### 1.3 The True Nature of Topographic Retrieval Biases in TROPOMI
As documented by *Lorente et al. (2021)*, residual terrain-related biases in TROPOMI $\text{XCH}_4$ arise not from barometric pressure, but from:
1. **Shortwave Infrared (SWIR) Surface Albedo Variations:** Mountains and vegetated escarpments (e.g., Western Ghats) have low SWIR albedo, reducing signal-to-noise ratios.
2. **Aerosol and Cloud Light-Path Scattering:** Surface elevation discontinuities create 3D photon-scattering path length deviations.
* **Study Treatment:** The operational RemoTeC retrieval algorithm incorporates the high-resolution GMTED2010 surface altitude database and applies an *a posteriori* albedo-dependent correction (*Lorente et al., 2021*). In this study, we respect the physical integrity of the Level-3 product and do not apply arbitrary empirical pressure scalings.

---

## 2. 2D Divergence Mass-Balance Flux: Methodological Scope and Limitations

### 2.1 Theoretical Formulation (Continuity Equation)
Under steady-state atmospheric conditions, the surface emission flux $Q(x, y)$ ($\text{mol} \cdot \text{m}^{-2} \cdot \text{s}^{-1}$) is related to the horizontal atmospheric flux divergence by the mass-balance continuity equation (*Beirle et al., 2011; Jacob et al., 2016*):

$$Q(x, y) = \nabla \cdot \big( \vec{U}_{\text{eff}}(x, y) \cdot \Omega(x, y) \big) + \frac{\Omega(x, y)}{\tau_{\text{eff}}}$$

where $\Omega(x, y)$ is the column enhancement ($\text{mol/m}^2$), $\vec{U}_{\text{eff}} = (u_{\text{eff}}, v_{\text{eff}})$ is the effective boundary layer horizontal wind vector, and $\tau_{\text{eff}}$ is the chemical sink lifetime.

### 2.2 Methodological Caveat on Temporal Resolution
* **The Steady-State Assumption:** The mass-balance divergence method developed by *Beirle et al. (2011)* was explicitly derived for **instantaneous wind fields matched to individual satellite overpasses**.
* **The Seasonal Composite Limitation:** Applying spatial derivatives ($\nabla \cdot$) to multi-month seasonal-mean composites paired with seasonal-mean winds violates the steady-state assumption, because wind directions shift continuously throughout a season. Calculating numerical divergence on a seasonal composite produces non-physical positive and negative flux artifacts.
* **Implemented Protocol in this Thesis:**
  1. For **seasonal composites**, wind vector fields are used strictly for **qualitative transport vector tracing** (evaluating whether plume elongation aligns with prevailing synoptic wind streamlines).
  2. Quantitative mass-balance emission flux calculations are restricted to **daily orbital overpass case studies** or evaluated using Lagrangian backward trajectories.

---

## 3. Lagrangian Trajectory Modeling (NOAA HYSPLIT)

To quantitatively disentangle upwind source contributions from downwind receptor concentrations without violating Eulerian continuity assumptions, we utilize the **NOAA Hybrid Single-Particle Lagrangian Integrated Trajectory (HYSPLIT) model** (*Stein et al., 2015*):

1. **Receptor Sites:** Coordinate centroids of major downwind agricultural districts that exhibit high methane anomalies but border industrial coal basins (e.g., Bankura and Purulia in West Bengal downwind of the Damodar Valley).
2. **Meteorological Driver:** Gridded 3D meteorological fields from ECMWF ERA5 (spatial resolution $0.25^\circ \times 0.25^\circ$, 37 pressure levels).
3. **Trajectory Configuration:**
   * 24-hour and 48-hour kinematic backward trajectories.
   * Release altitudes at $100\text{ m}$, $500\text{ m}$, and $1000\text{ m}$ above ground level (AGL) to sample the planetary boundary layer.
   * Endpoint clustering to determine the percentage of air parcels traversing upwind coal-mining basins versus rural agrarian plains.

---

## 4. Key References

1. **Lorente, A., et al. (2021).** *Methane retrieved from TROPOMI: improvement of the data product and validation of the first 2 years of measurements.* Atmospheric Measurement Techniques, 14(1), 665–684. https://doi.org/10.5194/amt-14-665-2021
2. **Beirle, S., Boersma, K. F., Platt, U., Lawrence, M. G., & Wagner, T. (2011).** *Megacity emissions and lifetimes of nitrogen oxides probed from space.* Science, 333(6050), 1737–1739. https://doi.org/10.1126/science.1207824
3. **Jacob, D. J., et al. (2016).** *Satellite observations of atmospheric methane and their value for quantifying national and subnational emissions: a review.* Atmospheric Chemistry and Physics, 16(22), 14371–14396. https://doi.org/10.5194/acp-16-14371-2016
4. **Stein, A. F., et al. (2015).** *NOAA's HYSPLIT atmospheric transport and dispersion modeling system.* Bulletin of the American Meteorological Society, 96(12), 2059–2077. https://doi.org/10.1175/BAMS-D-14-00110.1

---

## 5. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/05_hysplit/03_jharia_terrain_bias_test.py`.*

* **Figure 3.7.1:** Prevailing Seasonal Synoptic Wind Streamlines (ERA5 $10\text{-m}$ wind) Overlaid on Seasonal $\text{XCH}_4$ Composite Fields across India.
* **Figure 3.7.2:** Case Study of the Damodar Valley Plume: Spatial Correlation Between Winter Westerly Winds and Downwind Plume Extension into West Bengal.
* **Figure 3.7.3:** 48-Hour HYSPLIT Backward Trajectory Ensemble Clusters Originating from Agricultural Receptor Districts Bordering Mining Basins.
