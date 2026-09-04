# Thesis Defense Presentation Outline

## Slide 1: Title & Candidacy
- **Title:** Spatial-Temporal Methane Dynamics, Sectoral Attribution, and Terrain-Transport Bias Over India (2020–2025)
- **Presenter:** [Candidate Name]
- **Advisors / Committee:** [Advisors]
- **Affiliation:** Department of Earth & Planetary Sciences / Environmental Remote Sensing

## Slide 2: Motivation & The Climate Imperative
- Methane ($CH_4$): 84x warming impact over 20 years ($GWP_{20}$).
- India's unique source complexity: Rice paddies, livestock, coal basins, open waste.
- Absence of operational ground-truth monitoring network in India.

## Slide 3: Core Research Questions
- What are the 6-year multi-year trends and seasonal cycles over India?
- Does the Jharia coalfield exhibit terrain-transport bias venting into downwind agriculture?
- Can co-pollutant tracers ($NO_2, CO$) quantitatively separate fossil vs. biogenic sources?
- How do satellite enhancements reconcile with EDGAR v8.0 IPCC sectors?

## Slide 4: Data & Methodological Framework
- Copernicus Sentinel-5P TROPOMI ($qa\_value \ge 0.5$ in-script filtering).
- ERA5-Land reanalysis & NOAA GDAS1 3D winds.
- Compound key spatial join (`ST_CODE` + `DT_CODE`) on Census 2011 districts.
- 72-hour HYSPLIT backward trajectories + PSCF/CWT probability modeling.

## Slide 5: Seasonal Climatology & The Monsoon Cloud Gap
- Multi-year seasonal composites (Winter, PreMonsoon, Monsoon, PostMonsoon).
- Quantification of the Southwest Monsoon cloud observation gap (45–70% missing pixels).

## Slide 6: The Jharia Coalfield Case Study (Terrain-Transport Bias)
- Adaptation of Zheng et al. (2026) Shanxi model to Chota Nagpur Plateau.
- Contrasting stagnant vs. long-range transport days.
- Underestimation of coal basin emissions; misallocation to downwind agriculture.

## Slide 7: Multi-Pollutant Co-emission Fingerprinting
- Scatter correlations: $XCH_4$ vs. $NO_2$ (coal mining machinery, thermal plants).
- $XCH_4$ vs. $CO$ (crop residue burning in Punjab/Haryana).

## Slide 8: EDGAR Reconciliation & Sectoral Insights
- Sector-disaggregated comparison: Coal (1B1), Enteric (4A), Rice (4C), Waste (6A).
- Identification of spatial and temporal divergence.

## Slide 9: Conclusion & Policy Pathways
- Implications for the Global Methane Pledge and India's Green Credit Initiative.
- Operational necessity of transboundary transport correction in regional MRV.

## Slide 10: Acknowledgments & Q&A
- Questions & Discussion.
