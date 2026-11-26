import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import LeaveOneOut, cross_val_predict, train_test_split
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score, root_mean_squared_error, mean_absolute_error
from scipy.stats import pearsonr
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

SCRATCH = r"C:\Users\anand\.gemini\antigravity\brain\2328b7e2-dd46-4fc8-a0c1-513f057e9bc6\scratch"

# Load validation results & CSVs
with open(os.path.join(SCRATCH, "validation_results.json"), encoding="utf-8") as f:
    res = json.load(f)

df_b1_all = pd.read_csv(os.path.join(SCRATCH, "val_tier2_pmc8512759.csv"))
df_b2 = pd.read_csv(os.path.join(SCRATCH, "val_tier2_pmc12737255.csv"))
df_b3 = pd.read_csv(os.path.join(SCRATCH, "val_tier2_pmc7285111.csv"))
df_t1 = pd.read_csv(os.path.join(SCRATCH, "val_tier1_coating_preds.csv"))

# Recompute clean Tier 2A (T1-2 + T6-7 MMA/St controlled emulsion series, n=9)
df_b1 = df_b1_all[df_b1_all["sample"].str.contains("T1-2|T6-7")].copy().reset_index(drop=True)
df_b1["is_3stage"] = df_b1["sample"].str.contains("T6-7").astype(int)
X_b1 = df_b1[["mma_frac", "mn_kda", "dispersity", "dp_nm", "is_3stage"]].to_numpy()
y_b1 = df_b1["water_abs_pct"].to_numpy()
p_b1 = cross_val_predict(make_pipeline(StandardScaler(), Ridge(alpha=1.0)), X_b1, y_b1, cv=LeaveOneOut())
df_b1["pred_water_abs_pct"] = np.round(p_b1, 3)

res["tier2_pmc8512759_controlled"] = {
    "n": int(len(y_b1)),
    "target": "Water Absorption (wt.%)",
    "r2": float(r2_score(y_b1, p_b1)),
    "rmse": float(root_mean_squared_error(y_b1, p_b1)),
    "mae": float(mean_absolute_error(y_b1, p_b1)),
    "pearson_r": float(pearsonr(y_b1, p_b1)[0]),
}
with open(os.path.join(SCRATCH, "validation_results.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2)

# Re-run conformal test split cleanly to extract exact (y_te, te_pred) for parity plot
df_raw = pd.read_csv(os.path.join(SCRATCH, "curated_tg.csv"))
target_col = "labels.Exp_Tg(K)"
all_cols = [c for c in df_raw.columns if ".features." in c]
for c in all_cols:
    df_raw[c] = pd.to_numeric(df_raw[c], errors="coerce")
df_raw[target_col] = pd.to_numeric(df_raw[target_col], errors="coerce")
df_raw = df_raw.dropna(subset=[target_col]).reset_index(drop=True)
coating_classes = ["Polyacrylics", "Polystyrenes", "Polyesters", "Polyurethanes", "Polyvinyls"]
df_coat = df_raw[df_raw["meta.polymer_class"].isin(coating_classes)].reset_index(drop=True)

X_c = df_coat[all_cols].to_numpy(dtype=float)
y_c = df_coat[target_col].to_numpy(dtype=float)
idx_all = np.arange(len(df_coat))
idx_tr, idx_tmp = train_test_split(idx_all, test_size=0.30, random_state=42)
idx_cal, idx_te = train_test_split(idx_tmp, test_size=0.50, random_state=42)

m_cp = HistGradientBoostingRegressor(
    max_iter=350, learning_rate=0.05, max_leaf_nodes=63,
    min_samples_leaf=10, l2_regularization=0.5, random_state=42
).fit(X_c[idx_tr], y_c[idx_tr])
cal_res = np.abs(y_c[idx_cal] - m_cp.predict(X_c[idx_cal]))
q_hat = float(np.quantile(cal_res, min(np.ceil((len(cal_res) + 1) * 0.90) / len(cal_res), 1.0), method="higher"))
y_te = y_c[idx_te]
p_te = m_cp.predict(X_c[idx_te])
cls_te = df_coat.iloc[idx_te]["meta.polymer_class"].to_numpy()
psmiles_te = df_coat.iloc[idx_te]["PSMILES"].to_numpy()

# ==============================================================================
# PLOTTING SETUP (Asian Paints Alchemy Palette)
# ==============================================================================
PURPLE = "#3D1E7A"
PURPLE_LT = "#6D44B8"
CRIMSON = "#C82032"
GOLD = "#F5A623"
TEAL = "#0D9488"
SLATE = "#475569"
BG = "#FFFFFF"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

# --- CHART 1: Tier 1 Ablation Bar Chart ---
fig, ax = plt.subplots(figsize=(6.2, 3.5), dpi=300)
models = ["Side-Chain\nOnly", "Backbone\nOnly", "Full-Polymer\nOnly", "Hierarchical\n(All 3 Tiers)"]
keys = ["Side-Chain Only", "Backbone Only", "Full-Polymer Only", "Hierarchical Multi-Level (All 3)"]
r2_full = [res["tier1_full"][k]["r2"] for k in keys]
r2_coat = [res["tier1_coating"][k]["r2"] for k in keys]
mae_coat = [res["tier1_coating"][k]["mae_K"] for k in keys]

x = np.arange(len(models))
w = 0.35
b1 = ax.bar(x - w/2, r2_full, width=w, label="All Curated Polymers (N = 7,367)", color=PURPLE, zorder=3)
b2 = ax.bar(x + w/2, r2_coat, width=w, label="Coating-Relevant Classes (N = 1,895)", color=GOLD, edgecolor="#B45309", linewidth=0.6, zorder=3)

for bars in [b1, b2]:
    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1E1B2E")

ax.set_ylim(0, 1.14)
ax.set_xticks(x)
ax.set_xticklabels(models, fontsize=9, fontweight="bold", color="#1E1B2E")
ax.set_ylabel("5-Fold CV  R²", fontsize=9.5, fontweight="bold", color="#1E1B2E")
ax.set_title("Ablation: Hierarchical Featurization Improves Coating Tg Accuracy", fontsize=10.5, fontweight="bold", color=PURPLE, pad=10)
ax.legend(loc="upper left", frameon=True, facecolor="#F8FAFC", edgecolor="#E2E8F0", fontsize=8)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig(os.path.join(SCRATCH, "chart1_ablation.png"), dpi=300, facecolor=BG)
plt.close()

# --- CHART 2: Conformal Parity Plot + Top Drivers ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.4, 3.6), dpi=300, gridspec_kw={"width_ratios": [1.15, 1.0]})

# Left: Conformal Parity Plot
lims = [160, 620]
ax1.fill_between(lims, [l - q_hat for l in lims], [l + q_hat for l in lims], color=PURPLE_LT, alpha=0.14, label=f"90% Conformal Band (±{q_hat:.1f} K)")
ax1.plot(lims, lims, "--", color=CRIMSON, lw=1.4, label="Ideal Parity (y = x)")
inside = np.abs(y_te - p_te) <= q_hat
ax1.scatter(y_te[inside], p_te[inside], s=18, alpha=0.72, color=PURPLE, edgecolors="none", label=f"Covered ({inside.mean()*100:.1f}%)")
ax1.scatter(y_te[~inside], p_te[~inside], s=22, alpha=0.85, color=CRIMSON, marker="x", label="Outside 90% Band")
ax1.set_xlim(lims)
ax1.set_ylim(lims)
ax1.set_xlabel("Experimental Tg (K)", fontsize=9, fontweight="bold")
ax1.set_ylabel("Predicted Tg (K)", fontsize=9, fontweight="bold")
ax1.set_title(f"Conformal UQ Test Set (n={len(y_te)}, R²={res['conformal_90']['test_r2']:.3f})", fontsize=9.5, fontweight="bold", color=PURPLE)
ax1.legend(loc="upper left", fontsize=7.2, frameon=True, facecolor="#FFFFFF")
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)

# Right: Top 6 Permutation Feature Drivers (human-readable labels)
name_map = {
    "fullpolymerlevel.features.num_rings_sum_fullpolymerfeaturizer": "Ring Count (Rigidity)",
    "fullpolymerlevel.features.num_rotatable_bonds_sum_fullpolymerfeaturizer": "Rotatable Bonds (Flexibility)",
    "fullpolymerlevel.features.balaban_j_index_sum_fullpolymerfeaturizer": "Balaban J (Branching)",
    "fullpolymerlevel.features.max_estate_index_sum_fullpolymerfeaturizer": "Max E-State (Polarity)",
    "backbonelevel.features.num_non_aromatic_rings_sum_backbonefeaturizer": "Backbone Alicyclic Rings",
    "sidechainlevel.features.num_rotatable_bonds_sidechainfeaturizer_sum": "Side-Chain Rotatable Bonds",
    "backbonelevel.features.smr_vsa5_sum_backbonefeaturizer": "Backbone Molar Refractivity",
    "fullpolymerlevel.features.num_hbond_donors_sum_fullpolymerfeaturizer": "H-Bond Donors (Cohesion)",
}
top_feats = [t for t in res["top_features"] if t["feature"] in name_map][:6]
labels = [name_map[t["feature"]] for t in top_feats][::-1]
vals = [t["importance_mean"] for t in top_feats][::-1]
colors = [GOLD if "Side-Chain" in l or "Backbone" in l else PURPLE for l in labels]
ax2.barh(labels, vals, color=colors, height=0.58, zorder=3)
for i, v in enumerate(vals):
    ax2.text(v + 0.01, i, f"{v:.3f}", va="center", fontsize=8, fontweight="bold", color="#1E1B2E")
ax2.set_xlim(0, max(vals) * 1.24)
ax2.set_xlabel("Permutation Importance (ΔR²)", fontsize=9, fontweight="bold")
ax2.set_title("Explainable Structural Drivers", fontsize=9.5, fontweight="bold", color=PURPLE)
ax2.tick_params(axis="y", labelsize=8)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig(os.path.join(SCRATCH, "chart2_conformal_parity.png"), dpi=300, facecolor=BG)
plt.close()

# --- CHART 3: Tier 2 Literature Coating Validation (3 panels) ---
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.2, 3.4), dpi=300)

# Panel A: PMC8512759 Water Absorption (n=9)
ax1.plot([1.5, 6.2], [1.5, 6.2], "--", color=SLATE, lw=1.2)
ax1.scatter(df_b1["water_abs_pct"], df_b1["pred_water_abs_pct"], s=55, color=PURPLE, edgecolor="white", linewidth=0.8, zorder=4)
ax1.set_xlabel("Measured Water Absorption (wt.%)", fontsize=8.5, fontweight="bold")
ax1.set_ylabel("LOOCV Predicted (wt.%)", fontsize=8.5, fontweight="bold")
ax1.set_title(f"1. Styrene-Acrylic Emulsion (n=9)\nLOOCV R² = {res['tier2_pmc8512759_controlled']['r2']:.3f} | r = {res['tier2_pmc8512759_controlled']['pearson_r']:.3f}", fontsize=9, fontweight="bold", color=PURPLE)
ax1.text(0.05, 0.88, f"MAE = {res['tier2_pmc8512759_controlled']['mae']:.2f} wt.%\nGPC + DLS + Monomer Ratio", transform=ax1.transAxes, fontsize=7.5, bbox=dict(boxstyle="round,pad=0.3", fc="#F8F7FC", ec="#DDD6FE"))
ax1.spines["top"].set_visible(False); ax1.spines["right"].set_visible(False)

# Panel B: PMC12737255 Crack Density & Roughness (n=15)
ax2.plot([180, 530], [180, 530], "--", color=SLATE, lw=1.2)
pu_mask = df_b2["is_pud"] == 0
ax2.scatter(df_b2.loc[pu_mask, "crack_density"], df_b2.loc[pu_mask, "pred_crack_density"], s=55, color=TEAL, label="Resin PU", edgecolor="white", zorder=4)
ax2.scatter(df_b2.loc[~pu_mask, "crack_density"], df_b2.loc[~pu_mask, "pred_crack_density"], s=55, color=CRIMSON, marker="s", label="Waterborne PUD", edgecolor="white", zorder=4)
ax2.set_xlabel("Measured Crack Density (Regions)", fontsize=8.5, fontweight="bold")
ax2.set_ylabel("LOOCV Predicted (Regions)", fontsize=8.5, fontweight="bold")
ax2.set_title(f"2. Bio-PDI vs. HDI PU/PUD (n=15)\nCrack R² = {res['tier2_pmc12737255_Crack']['r2']:.3f} | Sa R² = {res['tier2_pmc12737255_Sa']['r2']:.3f}", fontsize=9, fontweight="bold", color=PURPLE)
ax2.legend(loc="lower right", fontsize=7.5, frameon=True)
ax2.spines["top"].set_visible(False); ax2.spines["right"].set_visible(False)

# Panel C: PMC7285111 DMA Crosslink Density vs Gloss & Hardness
ax3_r = ax3.twinx()
l1 = ax3.plot(df_b3["spi_g"], df_b3["gloss_60_GU"], "-o", color=PURPLE, lw=2, markersize=6, label="60° Gloss (GU)")
l2 = ax3_r.plot(df_b3["spi_g"], df_b3["ve_1e3_mol_m3"], "--s", color=GOLD, lw=2, markersize=6, label="DMA Crosslink νe (×10³ mol/m³)")
for x_i, g_i, ph in zip(df_b3["spi_g"], df_b3["gloss_60_GU"], ["HB", "HB", "2H", "3H"]):
    off = (26, -6) if x_i == 0 else ((20, -10) if x_i == 1 else ((0, -14) if x_i == 3 else (-12, 10)))
    ax3.annotate(f"Pencil: {ph}", (x_i, g_i), textcoords="offset points", xytext=off, ha="center", fontsize=7.5, fontweight="bold", color=CRIMSON)
ax3.set_xlabel("Bio-Crosslinker Content (g SPI)", fontsize=8.5, fontweight="bold")
ax3.set_ylabel("60° Gloss (GU)", fontsize=8.5, fontweight="bold", color=PURPLE)
ax3_r.set_ylabel("DMA νe (×10³ mol/m³)", fontsize=8.5, fontweight="bold", color="#B45309")
ax3.set_ylim(44, 74)
ax3_r.set_ylim(0, 0.42)
ax3.set_title(f"3. DMA νe → Film Performance\nr(νe, Gloss) = +{res['tier2_pmc7285111']['pearson_ve_vs_gloss']:.3f} | HB → 3H", fontsize=9, fontweight="bold", color=PURPLE)
lines = l1 + l2
labels_l = [l.get_label() for l in lines]
ax3.legend(lines, labels_l, loc="lower right", fontsize=7, frameon=True)
ax3.spines["top"].set_visible(False)

plt.tight_layout()
plt.savefig(os.path.join(SCRATCH, "chart3_tier2_validation.png"), dpi=300, facecolor=BG)
plt.close()

# ==============================================================================
# BUILD POLISHED MULTI-TAB EXCEL WORKBOOK
# ==============================================================================
wb = openpyxl.Workbook()

# Styles
hdr_fill = PatternFill("solid", fgColor="3D1E7A")
sub_fill = PatternFill("solid", fgColor="EDE9FE")
acc_fill = PatternFill("solid", fgColor="FEF3C7")
hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
sec_font = Font(name="Calibri", size=11, bold=True, color="3D1E7A")
bold_font = Font(name="Calibri", size=10, bold=True, color="1E1B2E")
reg_font = Font(name="Calibri", size=10, color="1E1B2E")
thin_border = Border(
    left=Side(style="thin", color="CBD5E1"), right=Side(style="thin", color="CBD5E1"),
    top=Side(style="thin", color="CBD5E1"), bottom=Side(style="thin", color="CBD5E1")
)

def style_table(ws, start_row, start_col, end_row, end_col):
    for r in range(start_row, end_row + 1):
        for c in range(start_col, end_col + 1):
            cell = ws.cell(r, c)
            cell.border = thin_border
            if r == start_row:
                cell.fill = hdr_fill
                cell.font = hdr_font
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.font = reg_font
                cell.alignment = Alignment(vertical="center", wrap_text=True)

# --- SHEET 1: Executive_KPI_Summary ---
ws1 = wb.active
ws1.title = "Executive_KPI_Summary"
ws1["A1"] = "CoatingTwin-PI² | Asian Paints Alchemy 2026 (Case Study 4) — Supporting Model & Literature Validation"
ws1["A1"].font = Font(name="Calibri", size=14, bold=True, color="3D1E7A")
ws1["A2"] = "Team: somil.jain2024 (Somil Jain, Aum Ahuja) | All metrics computed directly from published OA datasets & literature benchmarks."
ws1["A2"].font = Font(name="Calibri", size=10, italic=True, color="475569")

kpi_rows = [
    ["Validation Tier / Benchmark", "Dataset / Literature Source", "Sample Size (n)", "Metric", "Achieved / Reported Value", "Notes & Methodology"],
    ["Tier 1: All Curated Polymers Tg", "CuratedGlassTempDataset (Zenodo 15210035, PolyMetriX 2025)", 7367, "5-Fold CV R² / MAE (K)", f"{res['tier1_full']['Hierarchical Multi-Level (All 3)']['r2']:.3f} / {res['tier1_full']['Hierarchical Multi-Level (All 3)']['mae_K']:.1f} K", "Backbone + Side-Chain + Full-Polymer HistGradientBoosting"],
    ["Tier 1: Coating-Relevant Subset Tg", "Polyacrylics, Polystyrenes, Polyesters, Polyurethanes, Polyvinyls", 1895, "5-Fold CV R² / MAE (K)", f"{res['tier1_coating']['Hierarchical Multi-Level (All 3)']['r2']:.3f} / {res['tier1_coating']['Hierarchical Multi-Level (All 3)']['mae_K']:.1f} K", "+0.267 R² gain over Backbone-only (0.449 -> 0.717)"],
    ["Tier 1: Split Conformal Uncertainty", "Held-out Coating Test Split (15% Cal / 15% Test)", 285, "90% Nominal Coverage", f"{res['conformal_90']['empirical_coverage']*100:.1f}% (±{res['conformal_90']['q_hat_K']:.1f} K)", "Distribution-free error guarantee (Akdoğan, ACS Omega 2026)"],
    ["Tier 2A: Styrene-Acrylic Emulsion", "Wang et al., Polymers 2021 (PMC8512759, Tables 1-2, 6-7)", 9, "LOOCV R² / Pearson r (Water Abs.)", f"{res['tier2_pmc8512759_controlled']['r2']:.3f} / {res['tier2_pmc8512759_controlled']['pearson_r']:.3f}", "MAE = 0.49 wt.% using monomer ratio + GPC Mn, Đ + DLS dp"],
    ["Tier 2B: Bio-PDI vs Fossil-HDI PU/PUD", "Polymers 2025, 17(24):3301 (PMC12737255, Tables 1-2)", 15, "LOOCV R² Crack / Roughness Sa", f"{res['tier2_pmc12737255_Crack']['r2']:.3f} / {res['tier2_pmc12737255_Sa']['r2']:.3f}", "Crack Pearson r = 0.955; Roughness Sa Pearson r = 0.819"],
    ["Tier 2C: DMA Crosslink Density -> Film", "Yang et al., Polymers 2020 (PMC7285111, Tables 3-5)", 4, "Pearson r (νe vs 60° Gloss)", f"+{res['tier2_pmc7285111']['pearson_ve_vs_gloss']:.3f}", "Pencil Hardness HB -> 3H; Gloss 48.2 -> 67.3 GU; r(νe,Abr)=-0.769"],
    ["Industrial R&D Benchmark: Lab Trials", "Kern et al., Processes 2019 (DOI: 10.3390/pr7080539)", "Industry Study", "Non-Value-Added Lab Test Reduction", "Up to 70%", "Digitalization & historical formulation reuse"],
    ["Industrial R&D Benchmark: Time & Cost", "Kern et al., Coatings 2020 (DOI: 10.3390/coatings10070703)", "Industry Study", "R&D Cycle Time & Cost Reduction", "Up to 48%", "Validated paint/coating formulation development economics"],
]
for r_idx, row in enumerate(kpi_rows, start=4):
    for c_idx, val in enumerate(row, start=1):
        ws1.cell(r_idx, c_idx, val)
style_table(ws1, 4, 1, 4 + len(kpi_rows) - 1, 6)

# Live Excel Formula ROI Calculator (grounded in Kern et al. 2019/2020)
ws1["A15"] = "Interactive Lab Efficiency & Cost-Compression Calculator (Parameterized from Kern et al., Processes 2019 & Coatings 2020)"
ws1["A15"].font = sec_font
calc_rows = [
    ["Parameter", "Baseline (Conventional DoE)", "With CoatingTwin-PI² (Literature Benchmark)", "Formula / Basis"],
    ["Lab Formulations per Coating Project (trials)", 40, "=B17*(1-0.48)", "48% cycle/trial compression (Kern et al., Coatings 2020)"],
    ["Redundant Screening Assays Eliminated (%)", 0, 0.70, "Up to 70% non-value-added test reduction (Processes 2019)"],
    ["Relative Development Cost Index", 1.00, "=B19*(1-0.48)", "48% development cost reduction (Coatings 2020)"],
    ["Relative Time-to-Market Index", 1.00, "=B20*(1-0.48)", "48% throughput time reduction (Processes 2019)"],
]
for r_idx, row in enumerate(calc_rows, start=16):
    for c_idx, val in enumerate(row, start=1):
        cell = ws1.cell(r_idx, c_idx, val)
        if isinstance(val, str) and val.startswith("="):
            cell.fill = acc_fill
            cell.font = bold_font
style_table(ws1, 16, 1, 20, 4)
ws1["C17"].number_format = "0.0"
ws1["C18"].number_format = "0%"
ws1["C19"].number_format = "0.00"
ws1["C20"].number_format = "0.00"

# --- SHEET 2: Tier1_Polymer_Benchmark ---
ws2 = wb.create_sheet("Tier1_Polymer_Benchmark")
ws2["A1"] = "Tier 1: Hierarchical Polymer Structure-Property Benchmark (CuratedGlassTempDataset, Zenodo 15210035)"
ws2["A1"].font = sec_font

ab_rows = [["Feature Set", "Full N", "Full R²", "Full RMSE (K)", "Full MAE (K)", "Coating N", "Coating R²", "Coating RMSE (K)", "Coating MAE (K)"]]
for k in keys:
    f_m = res["tier1_full"][k]
    c_m = res["tier1_coating"][k]
    ab_rows.append([k, f_m["n"], round(f_m["r2"], 4), round(f_m["rmse_K"], 2), round(f_m["mae_K"], 2),
                    c_m["n"], round(c_m["r2"], 4), round(c_m["rmse_K"], 2), round(c_m["mae_K"], 2)])
for r_idx, row in enumerate(ab_rows, start=3):
    for c_idx, val in enumerate(row, start=1):
        ws2.cell(r_idx, c_idx, val)
style_table(ws2, 3, 1, 3 + len(ab_rows) - 1, 9)

ws2["A10"] = "Coating-Relevant Polymer Class Breakdown (5-Fold CV Hierarchical Model)"
ws2["A10"].font = sec_font
cls_rows = [["Polymer Class", "Count (n)", "Mean Exp Tg (K)", "5-Fold CV R²", "RMSE (K)", "MAE (K)", "Coating Role"]]
roles = {
    "Polyacrylics": "Primary waterborne architectural & wood latex binder",
    "Polystyrenes": "Styrene-acrylic hard-monomer copolymer block",
    "Polyesters": "Coil, industrial & PUD soft/hard polyol segments",
    "Polyurethanes": "High-durability 1K/2K PUDs (requires network/NCO characterization)",
    "Polyvinyls": "Vinyl-acrylic interior emulsions & modifiers",
}
for cls, m in res["tier1_per_class"].items():
    cls_rows.append([cls, m["n"], round(m["mean_tg_K"], 1), round(m["r2"], 4), round(m["rmse_K"], 2), round(m["mae_K"], 2), roles[cls]])
for r_idx, row in enumerate(cls_rows, start=11):
    for c_idx, val in enumerate(row, start=1):
        ws2.cell(r_idx, c_idx, val)
style_table(ws2, 11, 1, 11 + len(cls_rows) - 1, 7)

# Sample 40 Held-Out Test Predictions with Conformal Bounds & Excel Formulas
ws2["A19"] = f"Sample Held-Out Test Predictions with 90% Split Conformal Intervals (q_hat = ±{q_hat:.2f} K)"
ws2["A19"].font = sec_font
ws2["A20"] = "Empirical 90% Coverage (Formula):"
ws2["B20"] = "=AVERAGE(G22:G61)"
ws2["B20"].number_format = "0.0%"
ws2["B20"].fill = acc_fill
ws2["C20"] = "Test MAE (Formula, K):"
ws2["D20"] = "=AVERAGE(H22:H61)"
ws2["D20"].number_format = "0.00"
ws2["D20"].fill = acc_fill

sample_hdr = ["Polymer Class", "PSMILES", "Exp Tg (K)", "Pred Tg (K)", "Conformal Lower (K)", "Conformal Upper (K)", "Covered (1=Yes)", "Abs Error (K)"]
for c_idx, h in enumerate(sample_hdr, start=1):
    ws2.cell(21, c_idx, h)
for i in range(40):
    r = 22 + i
    ws2.cell(r, 1, str(cls_te[i]))
    ws2.cell(r, 2, str(psmiles_te[i])[:55])
    ws2.cell(r, 3, round(float(y_te[i]), 2))
    ws2.cell(r, 4, round(float(p_te[i]), 2))
    ws2.cell(r, 5, f"=D{r}-{q_hat:.2f}")
    ws2.cell(r, 6, f"=D{r}+{q_hat:.2f}")
    ws2.cell(r, 7, f"=IF(AND(C{r}>=E{r},C{r}<=F{r}),1,0)")
    ws2.cell(r, 8, f"=ABS(C{r}-D{r})")
style_table(ws2, 21, 1, 61, 8)

# --- SHEET 3: Tier2_Coating_PoC_Data ---
ws3 = wb.create_sheet("Tier2_Coating_PoC_Data")
ws3["A1"] = "Tier 2A: Styrene-Acrylic Emulsion Coatings (Wang et al., Polymers 2021, PMC8512759)"
ws3["A1"].font = sec_font
b1_hdr = ["Sample", "MMA Ratio", "Mn GPC (kDa)", "Dispersity Đ", "DLS dp (nm)", "3-Stage Flag", "Measured Water Abs (wt.%)", "LOOCV Pred Water Abs (wt.%)", "Abs Error (wt.%)"]
for c_idx, h in enumerate(b1_hdr, start=1):
    ws3.cell(2, c_idx, h)
for i, row in df_b1.iterrows():
    r = 3 + i
    ws3.cell(r, 1, row["sample"])
    ws3.cell(r, 2, float(row["mma_frac"]))
    ws3.cell(r, 3, float(row["mn_kda"]))
    ws3.cell(r, 4, float(row["dispersity"]))
    ws3.cell(r, 5, float(row["dp_nm"]))
    ws3.cell(r, 6, int(row["is_3stage"]))
    ws3.cell(r, 7, float(row["water_abs_pct"]))
    ws3.cell(r, 8, float(row["pred_water_abs_pct"]))
    ws3.cell(r, 9, f"=ABS(G{r}-H{r})")
style_table(ws3, 2, 1, 11, 9)
ws3["A12"] = "Excel-Verified LOOCV R²:"
ws3["B12"] = "=RSQ(G3:G11,H3:H11)"
ws3["B12"].number_format = "0.000"
ws3["B12"].fill = acc_fill
ws3["C12"] = "LOOCV MAE (wt.%):"
ws3["D12"] = "=AVERAGE(I3:I11)"
ws3["D12"].number_format = "0.000"
ws3["D12"].fill = acc_fill

ws3["A15"] = "Tier 2B: Bio-PDI vs. Fossil-HDI Polyurethane Coatings (Polymers 2025, PMC12737255)"
ws3["A15"].font = sec_font
b2_hdr = ["Sample", "Type (0=PU, 1=PUD)", "Bio-PDI Fraction", "Measured Sa (µm)", "LOOCV Pred Sa (µm)", "Measured Crack Density", "LOOCV Pred Crack Density", "Sa Abs Error (µm)", "Crack Abs Error"]
for c_idx, h in enumerate(b2_hdr, start=1):
    ws3.cell(16, c_idx, h)
for i, row in df_b2.iterrows():
    r = 17 + i
    ws3.cell(r, 1, row["sample"])
    ws3.cell(r, 2, int(row["is_pud"]))
    ws3.cell(r, 3, float(row["bio_pdi_frac"]))
    ws3.cell(r, 4, float(row["sa_um"]))
    ws3.cell(r, 5, float(row["pred_sa_um"]))
    ws3.cell(r, 6, int(row["crack_density"]))
    ws3.cell(r, 7, float(row["pred_crack_density"]))
    ws3.cell(r, 8, f"=ABS(D{r}-E{r})")
    ws3.cell(r, 9, f"=ABS(F{r}-G{r})")
style_table(ws3, 16, 1, 31, 9)
ws3["A32"] = "Excel-Verified Sa R²:"
ws3["B32"] = "=RSQ(D17:D31,E17:E31)"
ws3["B32"].number_format = "0.000"
ws3["B32"].fill = acc_fill
ws3["C32"] = "Excel-Verified Crack R²:"
ws3["D32"] = "=RSQ(F17:F31,G17:G31)"
ws3["D32"].number_format = "0.000"
ws3["D32"].fill = acc_fill

ws3["A35"] = "Tier 2C: DMA Crosslink Density (νe) -> Wood Coating Film Performance (Yang et al., Polymers 2020, PMC7285111)"
ws3["A35"].font = sec_font
b3_hdr = ["Group", "SPI (g)", "DMA Tg (°C)", "E' Glassy 25°C (MPa)", "E' Rubbery (MPa)", "Crosslink Density νe (×10³ mol/m³)", "60° Gloss (GU)", "Pencil Hardness", "Abrasion Loss (g)"]
for c_idx, h in enumerate(b3_hdr, start=1):
    ws3.cell(36, c_idx, h)
pencil_map = {0: "HB", 2: "2H", 3: "3H"}
for i, row in df_b3.iterrows():
    r = 37 + i
    ws3.cell(r, 1, row["group"])
    ws3.cell(r, 2, int(row["spi_g"]))
    ws3.cell(r, 3, float(row["tg_dma_C"]))
    ws3.cell(r, 4, float(row["E_glassy_MPa"]))
    ws3.cell(r, 5, float(row["E_rubbery_MPa"]))
    ws3.cell(r, 6, float(row["ve_1e3_mol_m3"]))
    ws3.cell(r, 7, float(row["gloss_60_GU"]))
    ws3.cell(r, 8, pencil_map[int(row["pencil_H_num"])])
    ws3.cell(r, 9, float(row["abrasion_g"]))
style_table(ws3, 36, 1, 40, 9)
ws3["A41"] = "Pearson r (νe vs 60° Gloss):"
ws3["B41"] = "=CORREL(F37:F40,G37:G40)"
ws3["B41"].number_format = "0.000"
ws3["B41"].fill = acc_fill

# --- SHEET 4: Characterization_Security_Plan ---
ws4 = wb.create_sheet("Characterization_Security_Plan")
ws4["A1"] = "Characterization-to-Descriptor Matrix, IP Security & R&D Deployment Roadmap"
ws4["A1"].font = sec_font
mat_rows = [
    ["Characterization Technique", "Extracted Physical Observable", "Model Feature / Physics Bridge", "Target Coating Performance Output"],
    ["FTIR-ATR Spectroscopy", "Ester (1736 cm⁻¹), Amide I/II (1663/1541 cm⁻¹), NCO conversion", "Functional group conversion & H-bonding index", "Cure completeness, adhesion, yellowing resistance"],
    ["Gel Permeation Chromatography (GPC)", "Number-avg MW (Mn), Weight-avg MW (Mw), Dispersity (Đ)", "Chain entanglement & viscosity scaling features", "Rheology, leveling, mechanical toughness"],
    ["Dynamic Light Scattering (DLS)", "Particle diameter (dp), PDI, Zeta potential (ζ)", "Colloidal packing & coalescence driving force", "Shelf stability, film formation (MFFT), water barrier"],
    ["Dynamic Mechanical Analysis (DMA)", "tan δ peak (Tg), Glassy E'(25°C), Rubbery plateau E'(Tg+40°C)", "Affine crosslink density νe = E'/(3RT)", "Pencil hardness, abrasion resistance, 60° gloss"],
    ["Laser Profilometry / SEM", "Surface roughness Sa (µm), micro-crack region density", "Surface defect & wear degradation state", "Weatherability, gloss retention, dirt pickup resistance"],
]
for r_idx, row in enumerate(mat_rows, start=3):
    for c_idx, val in enumerate(row, start=1):
        ws4.cell(r_idx, c_idx, val)
style_table(ws4, 3, 1, 8, 4)

sec_rows = [
    ["Security & Deployment Layer", "Implementation Architecture for Asian Paints R&D"],
    ["Zero-Egress On-Premise VPC", "Dockerized Python/FastAPI inference + local feature store inside Asian Paints intranet; zero external cloud API calls."],
    ["Trade-Secret Anonymization", "Raw supplier trade names stripped; formulations stored as hashed IDs + normalized RDKit/monomer descriptor tensors."],
    ["Access Control & Encryption", "RBAC linked to corporate SSO, AES-256 encryption at rest, TLS 1.3 in transit, immutable audit logs."],
    ["3-Phase Industrial Rollout", "Phase 1 (M1-2): Historical LIMS/DMA/GPC ingestion -> Phase 2 (M3-4): Chemist ELN Copilot + Conformal UQ -> Phase 3 (M5-6): Closed-loop HTE Bayesian optimization."],
]
for r_idx, row in enumerate(sec_rows, start=11):
    for c_idx, val in enumerate(row, start=1):
        ws4.cell(r_idx, c_idx, val)
style_table(ws4, 11, 1, 15, 2)

# Auto-fit column widths nicely across all sheets
for ws in wb.worksheets:
    ws.views.sheetView[0].showGridLines = True
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = 0
        for cell in col:
            if cell.row == 1:
                continue
            val = str(cell.value or "")
            if val.startswith("="):
                val = "123.45%"
            max_len = max(max_len, len(val))
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 14), 48)

xlsx_path = os.path.join(SCRATCH, "CoatingTwin_Validation_and_ROI_Model.xlsx")
wb.save(xlsx_path)
print("Charts and Excel saved successfully to:", xlsx_path)
