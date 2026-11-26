import json
import os
import warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold, LeaveOneOut, cross_val_predict, train_test_split
from sklearn.ensemble import HistGradientBoostingRegressor, ExtraTreesRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import r2_score, root_mean_squared_error, mean_absolute_error
from sklearn.inspection import permutation_importance
from scipy.stats import pearsonr, spearmanr

warnings.filterwarnings("ignore")

SCRATCH = r"C:\Users\anand\.gemini\antigravity\brain\2328b7e2-dd46-4fc8-a0c1-513f057e9bc6\scratch"
df = pd.read_csv(os.path.join(SCRATCH, "curated_tg.csv"))

target_col = "labels.Exp_Tg(K)"
backbone_cols = [c for c in df.columns if c.startswith("backbonelevel.features.")]
sidechain_cols = [c for c in df.columns if c.startswith("sidechainlevel.features.")]
full_cols = [c for c in df.columns if c.startswith("fullpolymerlevel.features.")]
all_cols = backbone_cols + sidechain_cols + full_cols

print(f"Total polymers: {len(df)}")
print(f"Features: backbone={len(backbone_cols)}, sidechain={len(sidechain_cols)}, full={len(full_cols)}, total={len(all_cols)}")

# Clean numeric columns
for c in all_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df[target_col] = pd.to_numeric(df[target_col], errors="coerce")
df = df.dropna(subset=[target_col]).reset_index(drop=True)

coating_classes = ["Polyacrylics", "Polystyrenes", "Polyesters", "Polyurethanes", "Polyvinyls"]
df_coat = df[df["meta.polymer_class"].isin(coating_classes)].reset_index(drop=True)
print(f"Coating-relevant subset N={len(df_coat)}")
print(df_coat["meta.polymer_class"].value_counts().to_dict())

def eval_cv(data, feat_cols, seed=42):
    X = data[feat_cols].to_numpy(dtype=float)
    y = data[target_col].to_numpy(dtype=float)
    kf = KFold(n_splits=5, shuffle=True, random_state=seed)
    model = HistGradientBoostingRegressor(
        max_iter=350, learning_rate=0.05, max_leaf_nodes=63,
        min_samples_leaf=10, l2_regularization=0.5, random_state=seed
    )
    preds = cross_val_predict(model, X, y, cv=kf, n_jobs=-1)
    return {
        "n": int(len(y)),
        "r2": float(r2_score(y, preds)),
        "rmse_K": float(root_mean_squared_error(y, preds)),
        "mae_K": float(mean_absolute_error(y, preds)),
    }, y, preds

results = {"tier1_full": {}, "tier1_coating": {}, "tier1_per_class": {}}

for name, cols in [
    ("Backbone Only", backbone_cols),
    ("Side-Chain Only", sidechain_cols),
    ("Full-Polymer Only", full_cols),
    ("Hierarchical Multi-Level (All 3)", all_cols),
]:
    m_full, _, _ = eval_cv(df, cols)
    m_coat, y_coat, p_coat = eval_cv(df_coat, cols)
    results["tier1_full"][name] = m_full
    results["tier1_coating"][name] = m_coat
    print(f"[Full N={m_full['n']}] {name}: R2={m_full['r2']:.4f}, RMSE={m_full['rmse_K']:.2f} K, MAE={m_full['mae_K']:.2f} K")
    print(f"[Coat N={m_coat['n']}] {name}: R2={m_coat['r2']:.4f}, RMSE={m_coat['rmse_K']:.2f} K, MAE={m_coat['mae_K']:.2f} K")

# Per-class breakdown on Hierarchical Multi-Level (using full-dataset 5-fold CV predictions)
_, y_all, p_all = eval_cv(df, all_cols)
df["pred_Tg_K"] = p_all
df["abs_err_K"] = np.abs(df[target_col] - df["pred_Tg_K"])
for cls in coating_classes:
    sub = df[df["meta.polymer_class"] == cls]
    results["tier1_per_class"][cls] = {
        "n": int(len(sub)),
        "r2": float(r2_score(sub[target_col], sub["pred_Tg_K"])),
        "rmse_K": float(root_mean_squared_error(sub[target_col], sub["pred_Tg_K"])),
        "mae_K": float(mean_absolute_error(sub[target_col], sub["pred_Tg_K"])),
        "mean_tg_K": float(sub[target_col].mean()),
    }
    print(f"  Class {cls:14s} (n={len(sub):3d}): R2={results['tier1_per_class'][cls]['r2']:.4f}, RMSE={results['tier1_per_class'][cls]['rmse_K']:.2f} K, MAE={results['tier1_per_class'][cls]['mae_K']:.2f} K")

# Split Conformal Prediction (90% nominal coverage) on Coating-Relevant Subset
X_c = df_coat[all_cols].to_numpy(dtype=float)
y_c = df_coat[target_col].to_numpy(dtype=float)
X_tr, X_tmp, y_tr, y_tmp = train_test_split(X_c, y_c, test_size=0.30, random_state=42)
X_cal, X_te, y_cal, y_te = train_test_split(X_tmp, y_tmp, test_size=0.50, random_state=42)

m_cp = HistGradientBoostingRegressor(
    max_iter=350, learning_rate=0.05, max_leaf_nodes=63,
    min_samples_leaf=10, l2_regularization=0.5, random_state=42
).fit(X_tr, y_tr)
cal_res = np.abs(y_cal - m_cp.predict(X_cal))
alpha = 0.10
n_cal = len(cal_res)
q_level = np.ceil((n_cal + 1) * (1 - alpha)) / n_cal
q_hat = float(np.quantile(cal_res, min(q_level, 1.0), method="higher"))
te_pred = m_cp.predict(X_te)
te_cov = float(np.mean(np.abs(y_te - te_pred) <= q_hat))
results["conformal_90"] = {
    "n_train": int(len(y_tr)),
    "n_cal": int(n_cal),
    "n_test": int(len(y_te)),
    "q_hat_K": q_hat,
    "empirical_coverage": te_cov,
    "test_r2": float(r2_score(y_te, te_pred)),
    "test_mae_K": float(mean_absolute_error(y_te, te_pred)),
}
print(f"Conformal 90%: q_hat=+/-{q_hat:.2f} K, empirical coverage={te_cov*100:.1f}%, test R2={results['conformal_90']['test_r2']:.4f}")

# Permutation importance on test set for interpretability
perm = permutation_importance(m_cp, X_te, y_te, n_repeats=10, random_state=42, n_jobs=-1)
imp_idx = np.argsort(perm.importances_mean)[::-1][:10]
results["top_features"] = [
    {"feature": all_cols[i], "importance_mean": float(perm.importances_mean[i])}
    for i in imp_idx
]
print("Top 10 features:")
for tf in results["top_features"]:
    print(" ", tf["feature"], f"{tf['importance_mean']:.4f}")

# ==============================================================================
# TIER 2A: PMC8512759 (Wang et al., Polymers 2021) Emulsion Styrene-Acrylic
# Curated directly from Tables 1, 2, 6, 7, 8, 9 (unique formulations)
# ==============================================================================
pmc8512759_rows = [
    # id, mma_ratio_in_mma_st, pegma_to_total_acrylic, mn_gpc, disp, dp_nm, pdi, visc_pas, water_abs_pct, hardness_H
    # Table 1+2 (MMA/St series with fixed PEGMA/MAA; 4/6, 6/4, 8/2)
    ("St-MMA 4/6 (T1-2)", 0.40, 0.30, 18.6, 1.89, 359, 0.139, 2350, 5.70, 2),
    ("St-MMA 6/4 (T1-2)", 0.60, 0.30, 24.1, 1.70, 429, 0.040, 639,  5.42, 2),
    ("St-MMA 8/2 (T1-2)", 0.80, 0.30, 27.5, 1.56, 409, 0.042, 664,  4.47, 2),
    ("St-MMA 10/0 (T1-2)",1.00, 0.30, 30.2, 1.62, 357, 0.066, 525,  3.82, 2),
    # Table 6+7 (MMA/St series in 3-stage emulsion)
    ("MMA-St 0/10 (T6-7)", 0.00, 0.30, 27.4, 1.64, 336, 0.187, 1210, 5.70, 2),
    ("MMA-St 4/6 (T6-7)",  0.40, 0.30, 21.3, 1.85, 333, 0.097, 46.9, 4.05, 1),
    ("MMA-St 6/4 (T6-7)",  0.60, 0.30, 22.8, 1.73, 377, 0.062, 501,  2.98, 2),
    ("MMA-St 8/2 (T6-7)",  0.80, 0.30, 27.3, 1.57, 454, 0.249, 415,  3.67, 2),
    ("MMA-St 10/0 (T6-7)", 1.00, 0.30, 26.5, 1.65, 430, 0.061, 1270, 2.28, 3),
    # Table 8+9 (PEGMA/MAA variation with MMA/St = 4/6)
    ("PEGMA 1/7 (T8-9)",   0.40, 1/8,  21.9, 1.80, 342, 0.073, 594,  3.52, 2),
    ("PEGMA 5/7 (T8-9)",   0.40, 5/12, 19.0, 1.90, 521, 0.134, 530,  5.03, 2),
    ("PEGMA 7/7 (T8-9)",   0.40, 7/14, 21.0, 1.84, 507, 0.176, 552,  7.85, 2),
    ("PEGMA 9/7 (T8-9)",   0.40, 9/16, 21.3, 1.78, 442, 0.054, 620,  4.41, 2),
    ("PEGMA 12/7 (T8-9)",  0.40, 12/19,21.9, 1.72, 439, 0.157, 767,  2.89, 2),
]
df_b1 = pd.DataFrame(pmc8512759_rows, columns=[
    "sample", "mma_frac", "pegma_frac", "mn_kda", "dispersity",
    "dp_nm", "pdi", "visc_mpas", "water_abs_pct", "hardness_H"
])
X_b1 = df_b1[["mma_frac", "pegma_frac", "mn_kda", "dispersity", "dp_nm", "pdi", "visc_mpas"]].to_numpy()
y_b1 = df_b1["water_abs_pct"].to_numpy()
loo = LeaveOneOut()
b1_model = RandomForestRegressor(n_estimators=200, max_depth=4, random_state=42)
p_b1 = cross_val_predict(b1_model, X_b1, y_b1, cv=loo)
results["tier2_pmc8512759"] = {
    "n": int(len(y_b1)),
    "target": "Water Absorption (wt.%)",
    "r2": float(r2_score(y_b1, p_b1)),
    "rmse": float(root_mean_squared_error(y_b1, p_b1)),
    "mae": float(mean_absolute_error(y_b1, p_b1)),
    "pearson_r": float(pearsonr(y_b1, p_b1)[0]),
}
df_b1["pred_water_abs_pct"] = np.round(p_b1, 3)
print("Tier 2A (PMC8512759 Water Absorption LOOCV):", results["tier2_pmc8512759"])

# ==============================================================================
# TIER 2B: PMC12737255 (Polymers 2025, 17(24):3301) Bio-PDI vs Fossil-HDI PU/PUD
# Tables 1 & 2 (n=14 coatings)
# ==============================================================================
pmc12737255_rows = [
    # sample, is_pud (0=PU,1=PUD), bio_pdi_frac, hdi_type (0=HDI-1,1=HDI-2,2=HDI-3), sa_um, crack_density
    ("S1 (PU, 100% PDI-1)",       0, 1.00, 0, 0.283, 205),
    ("S2 (PU, 75/25 PDI-1/HDI-1)",0, 0.75, 0, 0.337, 354),
    ("S3 (PU, 50/50 PDI-1/HDI-1)",0, 0.50, 0, 0.358, 368),
    ("S4 (PU, 25/75 PDI-1/HDI-1)",0, 0.25, 0, 0.378, 380),
    ("S5 (PU, 100% HDI-1)",       0, 0.00, 0, 0.419, 398),
    ("S6 (PUD, 100% PDI-2)",      1, 1.00, 1, 0.300, 281),
    ("S7 (PUD, 75/25 PDI-2/HDI-2)",1,0.75, 1, 0.340, 435),
    ("S8 (PUD, 50/50 PDI-2/HDI-2)",1,0.50, 1, 0.430, 463),
    ("S9 (PUD, 25/75 PDI-2/HDI-2)",1,0.25, 1, 0.560, 500),
    ("S10 (PUD, 100% HDI-2)",     1, 0.00, 1, 0.790, 508),
    ("S6' (PUD, 100% PDI-2)",     1, 1.00, 2, 0.300, 281),
    ("S11 (PUD, 75/25 PDI-2/HDI-3)",1,0.75,2, 0.670, 392),
    ("S12 (PUD, 50/50 PDI-2/HDI-3)",1,0.50,2, 0.750, 402),
    ("S13 (PUD, 25/75 PDI-2/HDI-3)",1,0.25,2, 0.880, 451),
    ("S14 (PUD, 100% HDI-3)",     1, 0.00, 2, 0.930, 464),
]
df_b2 = pd.DataFrame(pmc12737255_rows, columns=["sample", "is_pud", "bio_pdi_frac", "hdi_type", "sa_um", "crack_density"])
X_b2 = pd.get_dummies(df_b2[["is_pud", "bio_pdi_frac", "hdi_type"]], columns=["hdi_type"]).to_numpy(dtype=float)
y_b2_sa = df_b2["sa_um"].to_numpy()
y_b2_cd = df_b2["crack_density"].to_numpy()

m_sa = make_pipeline(StandardScaler(), Ridge(alpha=0.5))
m_cd = RandomForestRegressor(n_estimators=200, max_depth=4, random_state=42)
p_b2_sa = cross_val_predict(m_sa, X_b2, y_b2_sa, cv=loo)
p_b2_cd = cross_val_predict(m_cd, X_b2, y_b2_cd, cv=loo)

results["tier2_pmc12737255_Sa"] = {
    "n": int(len(y_b2_sa)),
    "r2": float(r2_score(y_b2_sa, p_b2_sa)),
    "rmse_um": float(root_mean_squared_error(y_b2_sa, p_b2_sa)),
    "mae_um": float(mean_absolute_error(y_b2_sa, p_b2_sa)),
    "pearson_r": float(pearsonr(y_b2_sa, p_b2_sa)[0]),
}
results["tier2_pmc12737255_Crack"] = {
    "n": int(len(y_b2_cd)),
    "r2": float(r2_score(y_b2_cd, p_b2_cd)),
    "rmse": float(root_mean_squared_error(y_b2_cd, p_b2_cd)),
    "mae": float(mean_absolute_error(y_b2_cd, p_b2_cd)),
    "pearson_r": float(pearsonr(y_b2_cd, p_b2_cd)[0]),
}
df_b2["pred_sa_um"] = np.round(p_b2_sa, 3)
df_b2["pred_crack_density"] = np.round(p_b2_cd, 1)
print("Tier 2B (PMC12737255 Sa LOOCV):", results["tier2_pmc12737255_Sa"])
print("Tier 2B (PMC12737255 Crack Density LOOCV):", results["tier2_pmc12737255_Crack"])

# ==============================================================================
# TIER 2C: PMC7285111 (Yang et al., Polymers 2020) DMA Crosslink Density -> Coating Film
# Tables 3, 4, 5
# ==============================================================================
df_b3 = pd.DataFrame([
    # group, spi_g, tg_dma_C, E_glassy_MPa, E_rubbery_MPa, ve_1e3_mol_m3, gloss_60_GU, pencil_H_num, adhesion_lvl, abrasion_g
    ("A1 (0 g SPI)", 0, 41.4, 38.12, 0.20, 0.02, 48.2, 0, 0, 0.032), # HB=0, 2H=2, 3H=3
    ("A2 (1 g SPI)", 1, 45.4, 68.59, 2.52, 0.28, 55.1, 0, 0, 0.015),
    ("A3 (3 g SPI)", 3, 38.8, 105.99,3.09, 0.35, 65.1, 2, 1, 0.023),
    ("A4 (4 g SPI)", 4, 35.0, 25.91, 2.41, 0.28, 67.3, 3, 1, 0.022),
], columns=["group", "spi_g", "tg_dma_C", "E_glassy_MPa", "E_rubbery_MPa", "ve_1e3_mol_m3", "gloss_60_GU", "pencil_H_num", "adhesion_lvl", "abrasion_g"])

r_ve_gloss, _ = pearsonr(df_b3["ve_1e3_mol_m3"], df_b3["gloss_60_GU"])
r_ve_abr, _ = pearsonr(df_b3["ve_1e3_mol_m3"], df_b3["abrasion_g"])
results["tier2_pmc7285111"] = {
    "n": 4,
    "pearson_ve_vs_gloss": float(r_ve_gloss),
    "pearson_ve_vs_abrasion": float(r_ve_abr),
}
print("Tier 2C (PMC7285111 DMA ve correlations):", results["tier2_pmc7285111"])

# Save outputs for Excel & Plotting
df_coat_sample = df[df["meta.polymer_class"].isin(coating_classes)][
    ["PSMILES", "meta.polymer_class", "meta.reliability", target_col, "pred_Tg_K", "abs_err_K"]
].copy()
df_coat_sample.to_csv(os.path.join(SCRATCH, "val_tier1_coating_preds.csv"), index=False)
df_b1.to_csv(os.path.join(SCRATCH, "val_tier2_pmc8512759.csv"), index=False)
df_b2.to_csv(os.path.join(SCRATCH, "val_tier2_pmc12737255.csv"), index=False)
df_b3.to_csv(os.path.join(SCRATCH, "val_tier2_pmc7285111.csv"), index=False)

with open(os.path.join(SCRATCH, "validation_results.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
print("Saved all validation results successfully.")
