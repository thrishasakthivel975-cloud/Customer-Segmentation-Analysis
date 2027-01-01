"""Customer Segmentation Analysis - reproducible analysis pipeline."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "customer_segmentation.csv"
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"
OUT.mkdir(exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)

# Load and clean
raw = pd.read_csv(DATA)
df = raw.copy()
initial_rows = len(df)
initial_duplicates = int(df.duplicated().sum())
df = df.drop_duplicates().copy()
missing_income_before = int(df["Income"].isna().sum())
df["Income"] = df["Income"].fillna(df["Income"].median())
df["Dt_Customer"] = pd.to_datetime(df["Dt_Customer"], format="%d-%m-%Y", errors="coerce")
# Feature engineering: spending and purchasing behaviour summaries.
spend_cols = ["MntWines", "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
purchase_cols = ["NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]
df["Total_Spend"] = df[spend_cols].sum(axis=1)
df["Total_Purchases"] = df[purchase_cols].sum(axis=1)
df["Age"] = 2014 - df["Year_Birth"]  # Dataset collection period is around 2012-2014; use birth year as relative age proxy.
df["Total_Household_Children"] = df["Kidhome"] + df["Teenhome"]
df["Campaign_Acceptances"] = df[["AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3", "AcceptedCmp4", "AcceptedCmp5", "Response"]].sum(axis=1)

# Use numerical customer-level behaviour/demographic variables; scale before distance-based clustering.
features = ["Income", "Age", "Recency", "Total_Spend", "Total_Purchases", "NumWebVisitsMonth", "NumDealsPurchases", "Total_Household_Children"]
X = df[features].replace([np.inf, -np.inf], np.nan)
X = X.fillna(X.median())
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Compare candidate k values; choose the highest silhouette score from k=2..7.
ks = list(range(2, 8))
evaluation = []
models = {}
for k in ks:
    model = KMeans(n_clusters=k, random_state=42, n_init=20)
    labels = model.fit_predict(X_scaled)
    score = silhouette_score(X_scaled, labels)
    evaluation.append({"k": k, "inertia": float(model.inertia_), "silhouette_score": float(score)})
    models[k] = model
eval_df = pd.DataFrame(evaluation)
chosen_k = int(eval_df.loc[eval_df["silhouette_score"].idxmax(), "k"])
model = models[chosen_k]
df["Cluster"] = model.labels_

# Cluster profile and interpretable names based on relative total spend.
profile = df.groupby("Cluster").agg(
    Customer_Count=("ID", "count"),
    Average_Age=("Age", "mean"),
    Average_Income=("Income", "mean"),
    Average_Total_Spend=("Total_Spend", "mean"),
    Average_Total_Purchases=("Total_Purchases", "mean"),
    Average_Recency=("Recency", "mean"),
    Average_Web_Visits=("NumWebVisitsMonth", "mean"),
    Average_Deal_Purchases=("NumDealsPurchases", "mean"),
    Average_Campaign_Acceptances=("Campaign_Acceptances", "mean")
).round(2)
spend_order = profile["Average_Total_Spend"].rank(method="first", ascending=False).astype(int)
n_segments = len(profile)
labels = {1: "High Spend Segment", 2: "Lower Spend Segment", 3: "Mid-Low Spend Segment", 4: "Lowest Spend Segment", 5: "Very Low Spend Segment", 6: "Lowest Spend Segment"}
profile["Segment_Name"] = spend_order.map(labels).fillna("Customer Segment")
df["Segment_Name"] = df["Cluster"].map(profile["Segment_Name"].to_dict())

# Save data outputs
df.to_csv(OUT / "customer_segments.csv", index=False)
profile.to_csv(OUT / "segment_profile.csv")
eval_df.to_csv(OUT / "cluster_evaluation.csv", index=False)

# Visualizations
plt.figure(figsize=(8, 5))
plt.plot(eval_df["k"], eval_df["inertia"], marker="o")
plt.title("Elbow Method - K-Means")
plt.xlabel("Number of clusters (k)"); plt.ylabel("Inertia"); plt.xticks(ks); plt.grid(alpha=.25); plt.tight_layout()
plt.savefig(CHARTS / "elbow_method.png", dpi=160); plt.close()

plt.figure(figsize=(8, 5))
plt.plot(eval_df["k"], eval_df["silhouette_score"], marker="o")
plt.title("Silhouette Score by Number of Clusters")
plt.xlabel("Number of clusters (k)"); plt.ylabel("Silhouette score"); plt.xticks(ks); plt.grid(alpha=.25); plt.tight_layout()
plt.savefig(CHARTS / "silhouette_scores.png", dpi=160); plt.close()

plt.figure(figsize=(9, 6))
for cluster, grp in df.groupby("Cluster"):
    plt.scatter(grp["Income"], grp["Total_Spend"], alpha=.62, s=25, label=f"{cluster}: {profile.loc[cluster, 'Segment_Name']}")
plt.title("Customer Segments: Income vs Total Spend")
plt.xlabel("Income"); plt.ylabel("Total Spend"); plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(CHARTS / "customer_segments_income_spend.png", dpi=160); plt.close()

plt.figure(figsize=(9, 5))
profile["Customer_Count"].plot(kind="bar")
plt.title("Number of Customers in Each Segment"); plt.xlabel("Cluster"); plt.ylabel("Customers"); plt.xticks(rotation=0); plt.tight_layout()
plt.savefig(CHARTS / "segment_customer_counts.png", dpi=160); plt.close()

category_profile = df.groupby("Segment_Name")[spend_cols].mean().sort_values("MntWines", ascending=False)
ax = category_profile.plot(kind="bar", figsize=(11, 6))
ax.set_title("Average Product Category Spend by Segment"); ax.set_xlabel("Customer Segment"); ax.set_ylabel("Average Amount Spent"); plt.xticks(rotation=20, ha="right"); plt.tight_layout()
plt.savefig(CHARTS / "product_spend_by_segment.png", dpi=160); plt.close()

channel_profile = df.groupby("Segment_Name")[purchase_cols].mean()
ax = channel_profile.plot(kind="bar", figsize=(9, 5))
ax.set_title("Average Purchases by Channel and Segment"); ax.set_xlabel("Customer Segment"); ax.set_ylabel("Average Number of Purchases"); plt.xticks(rotation=20, ha="right"); plt.tight_layout()
plt.savefig(CHARTS / "purchase_channels_by_segment.png", dpi=160); plt.close()

summary = {
    "rows_original": int(initial_rows), "rows_after_deduplication": int(len(df)),
    "duplicate_rows_found": initial_duplicates, "missing_income_values_imputed": missing_income_before,
    "features_used": features, "candidate_k": ks, "selected_k": chosen_k,
    "selected_silhouette_score": float(eval_df.loc[eval_df.k == chosen_k, "silhouette_score"].iloc[0]),
    "segment_profile": profile.reset_index().to_dict(orient="records")
}
(OUT / "analysis_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

# Machine-generated report text based on actual output
lines = ["# Customer Segmentation Analysis - Results", "", f"- Original records: {initial_rows}", f"- Records after removing exact duplicates: {len(df)}", f"- Exact duplicate rows found: {initial_duplicates}", f"- Missing Income values filled with median: {missing_income_before}", f"- Selected cluster count: {chosen_k}", f"- Silhouette score for selected model: {summary['selected_silhouette_score']:.4f}", "", "## Segment profile", profile.to_markdown(), "", "## Cluster evaluation", eval_df.round(4).to_markdown(index=False), "", "## Interpretation note", "Segment names are assigned by ranking the clusters' average total spend. They are descriptive labels, not pre-existing customer categories.", ""]
(OUT / "results_summary.md").write_text("\n".join(lines), encoding="utf-8")
print(f"Analysis complete: {len(df)} customers, k={chosen_k}, silhouette={summary['selected_silhouette_score']:.4f}")
print(profile.to_string())
