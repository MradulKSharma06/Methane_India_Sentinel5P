# Methodological Note 05: The COVID-19 Lockdown Quasi-Experiment and Sectoral Decoupling Elasticity

**Study Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)  
**Target Chapter:** Chapter 3: Research Methodology (Section 3.6: Quasi-Experimental Evaluation of the 2020 Lockdown Perturbation)  
**Status:** ⚠️ Valid Method with Corrected Literature Framing (Multi-Mechanism Attribution)  

---

## 1. Mathematical Formulation

### 1.1 Decoupling Elasticity Factor ($\varepsilon_{\text{lockdown}}$)
The nationwide lockdown imposed across India from March 25 to May 31, 2020, induced an unprecedented, abrupt curtailment of fossil fuel combustion (vehicular transport, manufacturing, and non-essential commercial operations). 

To quantify the degree to which regional methane concentrations responded to or decoupled from this combustion crash, we define the **Decoupling Elasticity Factor ($\varepsilon_{\text{lockdown}}$)** for each spatial unit (district or grid cell $i$):

$$\varepsilon_{\text{lockdown}}(i) = \frac{\% \Delta \text{XCH}_{4, \text{lockdown}}(i)}{\% \Delta \text{NO}_{2, \text{lockdown}}(i)}$$

where percentage perturbations during the Pre-Monsoon 2020 lockdown window are normalized against the post-lockdown reference climatology (2022–2025 mean):

$$\% \Delta \text{XCH}_{4, \text{lockdown}}(i) = \left( \frac{\text{XCH}_{4, 2020}(i) - \overline{\text{XCH}}_{4, 2022\text{--}2025}(i)}{\overline{\text{XCH}}_{4, 2022\text{--}2025}(i)} \right) \times 100\%$$

$$\% \Delta \text{NO}_{2, \text{lockdown}}(i) = \left( \frac{\text{NO}_{2, 2020}(i) - \overline{\text{NO}}_{2, 2022\text{--}2025}(i)}{\overline{\text{NO}}_{2, 2022\text{--}2025}(i)} \right) \times 100\%$$

### 1.2 Diagnostic Decision Rules
* $\varepsilon_{\text{lockdown}} \approx 0$ (or slightly negative): **Complete Combustion Decoupling.** Indicates that local methane emissions continued unabated despite a $30\%\text{ to }60\%$ plunge in combustion $\text{NO}_x$. Confirms biogenic (enteric fermentation / rice paddy) or essential fossil venting (coal mining).
* $\varepsilon_{\text{lockdown}} > 0.5$: **Direct Combustion Coupling.** Indicates that local methane enhancements fell concurrently with combustion tracers. Confirms industrial boilers, transport, or commercial fuel combustion dominance.

---

## 2. Corrected Atmospheric Literature Framing

### 2.1 The Overstatement in Early Literature
Early atmospheric commentary during 2020 hypothesized that the global methane growth spike (which reached $\approx 15\text{ ppb/year}$ in 2020 and $\approx 17\text{ ppb/year}$ in 2021) was almost entirely an atmospheric chemistry artifact: namely, that the sharp drop in vehicular/industrial $\text{NO}_x$ reduced tropospheric hydroxyl radical ($\text{OH}$) production, collapsing the primary chemical sink of methane (*Laughner et al., 2021*).

### 2.2 The Balanced Scientific Consensus (ACP & Science Syntheses)
Subsequent global modeling and atmospheric inversion studies (*Stevenson et al., 2022; Feng et al., 2023*) demonstrated that while the $\text{OH}$-sink reduction was real, it explains only **part** of the observed growth rate:
1. **The Sink Contribution:** *Stevenson et al. (2022)* quantified that $\text{NO}_x$-driven $\text{OH}$ reductions contributed approximately $4.8\text{ ppb/year}$ ($\approx 30\%\text{ to }40\%$) to the 2020 growth anomaly.
2. **The Wetland Emission Contribution:** A major share of the global 2020–2022 surge was driven by actual surface emission increases—primarily climate-driven wetland expansion and enhanced biogenic emissions across the tropics triggered by a prolonged multi-year La Niña phase (*Feng et al., 2023*).
3. **The India-Specific Inversion Finding:** Crucially, global atmospheric inversion models (*Feng et al., 2023, ACP, Table 3*) found that India’s total national methane emissions in 2020 actually **decreased slightly or remained flat relative to 2019** in the aggregate. 

Therefore, in this thesis, we do **not** assume a uniform national signal. Instead, we use the lockdown as a high-contrast spatial probe to analyze how different economic sectors and geographic regions responded individually.

---

## 3. Scientific Rationale for the Indian Context

In India, the 2020 lockdown acted as a rigorous **natural experiment**:
* **Sectors That Shut Down:** Urban transportation, inter-city logistics, brick kilns, and non-essential manufacturing halted abruptly.
* **Sectors That Remained Active (Essential Services):** 
  * Thermal power generation and coal mining were legally designated essential infrastructure; open-cast coal mines in Jharia and Raniganj continued extracting and venting.
  * Agricultural operations, rural dairy herds, and food supply chains were exempt from movement bans.

This stark operational divide provides a natural discriminant: if a plume over the Damodar Valley or Indo-Gangetic Plain remained elevated in April–May 2020 while surrounding $\text{NO}_2$ dropped to baseline lows, satellite data empirically proves that the methane source is non-combustion fugitive gas or biogenic activity.

---

## 4. Methodological Caveat & Implementation Constraint

**Constraint:** The decoupling elasticity factor $\varepsilon_{\text{lockdown}}$ must not be used in isolation as definitive proof of source attribution. 
* It is susceptible to local meteorological anomalies (e.g., unusual boundary layer heights during April 2020).
* **Required Cross-Check:** Any district classified as "decoupled" via $\varepsilon \approx 0$ must also exhibit an RMA enhancement ratio ($\text{ER}_{\text{CH}_4 / \text{NO}_2}$) consistent with biogenic or coalbed venting signatures (Methodological Note 04).

---

## 5. Key References

1. **Laughner, J. L., et al. (2021).** *Societal shifts due to COVID-19 reveal large anomalies in atmospheric nitrogen oxides and methane.* Proceedings of the National Academy of Sciences, 118(43), e2109481118. https://doi.org/10.1073/pnas.2109481118
2. **Stevenson, D. S., et al. (2022).** *Impacts on methane of COVID-19 lockdown emission reductions.* Atmospheric Chemistry and Physics, 22(22), 14243–14252. https://doi.org/10.5194/acp-22-14243-2022
3. **Feng, L., et al. (2023).** *Atmospheric methane increases in 2020 and 2021: did the COVID-19 lockdown play a role?* Atmospheric Chemistry and Physics, 23(8), 4863–4880. https://doi.org/10.5194/acp-23-4863-2023

---

## 6. Empirical Results & Artifact Placeholders

*This section will be populated upon execution of `03_scripts/03_attribution/`.*

* **Table 3.6.1:** Pre-Monsoon 2020 vs. 2022–2025 Climatology Percentage Changes ($\% \Delta \text{XCH}_4$ vs. $\% \Delta \text{NO}_2$) across Major Industrial vs. Agricultural Districts.
* **Figure 3.6.1:** National Dual-Panel Map: Pre-Monsoon 2020 Percentage Drop in $\text{NO}_2$ vs. Concurrently Observed $\text{XCH}_4$ Anomalies.
* **Figure 3.6.2:** Spatial Distribution of the Decoupling Elasticity Factor ($\varepsilon_{\text{lockdown}}$) across Indian Administrative Districts.
