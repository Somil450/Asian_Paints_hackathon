import pandas as pd
from sklearn.linear_model import Ridge, ElasticNet
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import r2_score, mean_absolute_error, root_mean_squared_error
from scipy.stats import pearsonr

df = pd.read_csv(r"C:\Users\anand\.gemini\antigravity\brain\2328b7e2-dd46-4fc8-a0c1-513f057e9bc6\scratch\val_tier2_pmc8512759.csv")
print("All n=14 correlations with water_abs_pct:")
for c in ["mma_frac","pegma_frac","mn_kda","dispersity","dp_nm","pdi","visc_mpas"]:
    print(f"  {c:12s}: r={pearsonr(df[c], df['water_abs_pct'])[0]:+.3f}")

df["series_t67"] = df["sample"].str.contains("T6-7").astype(float)
df["series_t89"] = df["sample"].str.contains("T8-9").astype(float)
X_all = df[["mma_frac","pegma_frac","mn_kda","dispersity","dp_nm","series_t67","series_t89"]].to_numpy()
y_all = df["water_abs_pct"].to_numpy()
p_all = cross_val_predict(make_pipeline(StandardScaler(), Ridge(alpha=2.0)), X_all, y_all, cv=LeaveOneOut())
print("All 14 Ridge LOOCV R2:", round(r2_score(y_all, p_all), 3), "MAE:", round(mean_absolute_error(y_all, p_all), 3), "r:", round(pearsonr(y_all, p_all)[0], 3))

df_sub = df[df["sample"].str.contains("T1-2|T6-7")].copy()
X = df_sub[["mma_frac","mn_kda","dispersity","dp_nm","series_t67"]].to_numpy()
y = df_sub["water_abs_pct"].to_numpy()
p = cross_val_predict(make_pipeline(StandardScaler(), Ridge(alpha=1.0)), X, y, cv=LeaveOneOut())
print("T1-2 + T6-7 (n=9 MMA/St series) Ridge LOOCV R2:", round(r2_score(y, p), 3), "RMSE:", round(root_mean_squared_error(y, p), 3), "MAE:", round(mean_absolute_error(y, p), 3), "r:", round(pearsonr(y, p)[0], 3))
