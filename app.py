from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "outputs" / "customer_segments.csv"
PROFILE = ROOT / "outputs" / "segment_profile.csv"

st.set_page_config(page_title="Customer Segmentation Dashboard", page_icon="🛍️", layout="wide")
st.title("🛍️ Customer Segmentation Dashboard")
st.caption("Explore customer groups using demographics, spending behaviour and purchase channels.")

if not DATA.exists() or not PROFILE.exists():
    st.error("Analysis outputs are missing. Run `python analysis.py` first.")
    st.stop()

df = pd.read_csv(DATA)
profile = pd.read_csv(PROFILE)

with st.sidebar:
    st.header("Dashboard filters")
    segments = sorted(df["Segment_Name"].dropna().unique().tolist())
    selected = st.multiselect("Customer segments", segments, default=segments)
    marital_values = sorted(df["Marital_Status"].dropna().unique().tolist())
    marital = st.multiselect("Marital status", marital_values, default=marital_values)

filtered = df[df["Segment_Name"].isin(selected) & df["Marital_Status"].isin(marital)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Customers", f"{len(filtered):,}")
c2.metric("Average income", f"${filtered['Income'].mean():,.0f}" if len(filtered) else "—")
c3.metric("Average total spend", f"${filtered['Total_Spend'].mean():,.0f}" if len(filtered) else "—")
c4.metric("Average purchases", f"{filtered['Total_Purchases'].mean():.1f}" if len(filtered) else "—")

if filtered.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

left, right = st.columns(2)
with left:
    fig = px.scatter(filtered, x="Income", y="Total_Spend", color="Segment_Name", hover_data=["ID", "Age", "Total_Purchases"], title="Income vs Total Spend")
    st.plotly_chart(fig, use_container_width=True)
with right:
    count = filtered.groupby("Segment_Name", as_index=False).size().rename(columns={"size":"Customers"})
    fig = px.bar(count, x="Segment_Name", y="Customers", color="Segment_Name", title="Customers by Segment")
    st.plotly_chart(fig, use_container_width=True)

spend_cols = ["MntWines", "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
channel_cols = ["NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]
left, right = st.columns(2)
with left:
    product = filtered.groupby("Segment_Name")[spend_cols].mean().reset_index().melt(id_vars="Segment_Name", var_name="Product category", value_name="Average spend")
    fig = px.bar(product, x="Segment_Name", y="Average spend", color="Product category", barmode="group", title="Product Category Spending")
    st.plotly_chart(fig, use_container_width=True)
with right:
    channel = filtered.groupby("Segment_Name")[channel_cols].mean().reset_index().melt(id_vars="Segment_Name", var_name="Purchase channel", value_name="Average purchases")
    fig = px.bar(channel, x="Segment_Name", y="Average purchases", color="Purchase channel", barmode="group", title="Purchase Channel Behaviour")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Segment characteristics")
show_cols = [c for c in ["Cluster", "Segment_Name", "Customer_Count", "Average_Age", "Average_Income", "Average_Total_Spend", "Average_Total_Purchases", "Average_Recency"] if c in profile.columns]
st.dataframe(profile[show_cols], use_container_width=True, hide_index=True)

st.subheader("Filtered customer records")
st.dataframe(filtered.head(100), use_container_width=True, hide_index=True)
st.download_button("Download filtered customer data (CSV)", filtered.to_csv(index=False).encode("utf-8"), "filtered_customer_segments.csv", "text/csv")

st.info("Interpretation: cluster names are ranked by average total spend. They are descriptive profiles, not predictions of an individual customer's future behaviour. This dataset contains historical marketing and purchase summaries, not live transaction data.")
