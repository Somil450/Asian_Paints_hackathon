# Asian Paints Alchemy 2026 — Case Study 4 Submission

**Team:** `somil.jain2024` (Somil Jain, Aum Ahuja)  
**Case Study 4:** *Structure–Property Relationship of Polymers and Coating Formulations via Advanced Characterization and/or Modelling, Simulation and Artificial Intelligence*

---

## Overview

This repository contains the end-to-end validation pipeline, peer-reviewed literature datasets, generated figures, supporting Excel workbook, and final 5-slide Phase I PowerPoint submission for **Multi-Scale Structure–Property Prediction for Waterborne Coatings**.

### Key Methodology
1. **Hierarchical Molecular Topology (Tier 1):** Decomposes polymer repeat units (`PSMILES`) into backbone, side-chain, and full-polymer descriptors (`RDKit` / `PolyMetriX`) trained with L2-regularized `HistGradientBoostingRegressor`.
2. **Characterization-Coupled Bridge (Tier 2):** Integrates experimental lab observables—**FTIR-ATR** conversion, **GPC** ($M_n, Đ$), **DLS** ($d_p, \text{PDI}, \zeta$), **DMA** ($\tan\delta\ T_g$, $E'$, affine crosslink density $\nu_e = E'/(3RT)$), and **Laser Profilometry / SEM** ($S_a$, crack density)—to predict coating film properties.
3. **Split Conformal Uncertainty Quantification ($\alpha = 0.10$):** Calibrates distribution-free prediction intervals ($\pm\hat{q}$) to flag out-of-domain monomers and formulations prior to synthesis.

---

## Verified Validation Results (Zero Assumed Data)

| Validation Tier | Dataset / Peer-Reviewed Source | Sample Size | Key Results |
| :--- | :--- | :---: | :--- |
| **Tier 1: Full Polymer $T_g$** | CuratedGlassTempDataset (Zenodo `15210035`, *PolyMetriX* 2025) | 7,367 | 5-fold CV $R^2 = 0.889$, RMSE $= 37.53\text{ K}$, MAE $= 25.59\text{ K}$ |
| **Tier 1: Coating-Relevant Subset** | Polyacrylics, Polystyrenes, Polyesters, Polyurethanes, Polyvinyls | 1,895 | 5-fold CV $R^2 = 0.717$ ($+0.267$ over backbone-only $0.449$), MAE $= 27.38\text{ K}$ |
| **Tier 1: Split Conformal (90% Target)** | Held-out coating test split | 285 | **89.8% empirical coverage** ($\hat{q} = \pm 61.14\text{ K}$, test $R^2 = 0.713$) |
| **Tier 2A: Styrene-Acrylic Emulsion** | Wang et al., *Polymers* 2021 (`PMC8512759`) | 9 | Water absorption LOOCV $R^2 = 0.741$, MAE $= 0.49\text{ wt.\%}$, $r = 0.892$ |
| **Tier 2B: Bio-PDI vs. HDI PU/PUD** | *Polymers* 2025, 17(24):3301 (`PMC12737255`) | 15 | Crack density LOOCV $R^2 = 0.857$ ($r = 0.955$); Roughness $S_a$ $R^2 = 0.662$ ($\text{MAE} = 0.10\ \mu\text{m}$) |
| **Tier 2C: DMA $\nu_e \rightarrow$ Film Quality** | Yang et al., *Polymers* 2020 (`PMC7285111`) | 4 | $\nu_e$ vs. 60° Gloss $r = +0.829$ ($48.2 \rightarrow 67.3\text{ GU}$); Pencil Hardness $\text{HB} \rightarrow \text{3H}$ |

---

## Repository Structure

```text
├── scripts/
│   ├── run_validation.py            # Tier-1 & Tier-2 ML training, 5-fold/LOO CV, Conformal UQ
│   ├── check_b1.py                  # Controlled MMA/St emulsion LOOCV analysis (PMC8512759)
│   ├── generate_charts_and_excel.py # Generates 300-DPI figures & 4-tab Excel workbook
│   ├── build_ppt.py                 # Builds the 5-slide widescreen PPTX
│   └── embed_excel_and_export.py    # Embeds Excel workbook via PowerPoint OLE & exports PNGs
├── data/
│   ├── validation_results.json      # Exact cross-validation & conformal metrics
│   ├── val_tier1_coating_preds.csv  # Tier-1 coating-subset predictions
│   ├── val_tier2_pmc8512759.csv     # Styrene-acrylic emulsion dataset & LOOCV predictions
│   ├── val_tier2_pmc12737255.csv    # Bio-PDI vs. HDI PU/PUD wear dataset & LOOCV predictions
│   └── val_tier2_pmc7285111.csv     # DMA crosslink density & wood coating film dataset
└── outputs/
    ├── Asian_Paints_Alchemy_2026_CaseStudy4_somil_jain2024_v2.pptx
    ├── CoatingTwin_Validation_and_ROI_Model.xlsx
    ├── charts/                      # chart1_ablation.png, chart2_conformal_parity.png, chart3_tier2_validation.png
    └── slides/                      # Slide1.PNG – Slide5.PNG rendered previews
```

---

## Setup & Reproduction

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Download the curated polymer $T_g$ benchmark dataset (`LAMALAB_CURATED_Tg_structured_polymerclass.csv`) from Zenodo record `15210035`:
   ```bash
   curl -L "https://zenodo.org/records/15210035/files/LAMALAB_CURATED_Tg_structured_polymerclass.csv?download=1" -o curated_tg.csv
   ```
3. Note: The scripts in `scripts/` retain the exact directory paths used during generation on Windows; update `SCRATCH` / `TPL_DIR` at the top of each script if running in a different folder.

---

## References & Data Licenses
- **CuratedGlassTempDataset:** Zenodo `15210035` (*PolyMetriX* / LamaLab 2025)
- **Wang et al. (2021):** *Polymers* 13(19):3348 (`PMC8512759`, DOI: `10.3390/polym13193348`)
- **Bio-PDI vs. Fossil-HDI PU/PUD (2025):** *Polymers* 17(24):3301 (`PMC12737255`, DOI: `10.3390/polym17243301`)
- **Yang et al. (2020):** *Polymers* 12(5):1137 (`PMC7285111`, DOI: `10.3390/polym12051137`)
- **Kern et al. (2019, 2020):** *Processes* 7(8):539 (`10.3390/pr7080539`); *Coatings* 10(7):703 (`10.3390/coatings10070703`)
- **Akdoğan (2026):** *ACS Omega* (`10.1021/acsomega.6c02607`)
- **Europe PMC Terms:** Open-access tables were retrieved via [Europe PMC](https://europepmc.org/); consult individual article licenses for reuse terms.
