import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Glowistry D2C Analytics Dashboard", layout="wide")

st.title("💡 Glowistry – Data-Driven D2C Analytics Dashboard")
st.markdown("""
This app helps **Glowistry**, a D2C skincare startup, analyze its marketing performance
to **reduce Customer Acquisition Cost (CAC)** and **increase retention** using data analytics.
Upload the provided CSV dataset to begin.
""")

# -------------------------------
# FILE UPLOAD
# -------------------------------
uploaded_file = st.file_uploader("📂 Upload your dataset (CSV)", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    # -------------------------------
    # DATA CLEANING
    # -------------------------------
    st.subheader("🧹 Data Cleaning and Preparation")

    # Standardize column names
    df.columns = df.columns.str.strip().str.replace(" ", "_")

    # Ensure expected columns exist
    expected_cols = [
        "CustomerID", "AcquisitionChannel", "CAC", "VisitsToWebsite",
        "Signup", "FirstPurchase", "RepeatPurchase",
        "EngagementRate", "CLV", "Profitable"
    ]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = np.nan

    # Clean text columns
    df["AcquisitionChannel"] = df["AcquisitionChannel"].astype(str).str.title().str.strip()

    # Handle missing numeric data
    num_cols = ["CAC", "CLV", "EngagementRate", "VisitsToWebsite"]
    for col in num_cols:
        df[col].fillna(df[col].median(), inplace=True)

    # Convert binary columns to int (0 or 1)
    bin_cols = ["Signup", "FirstPurchase", "RepeatPurchase", "Profitable"]
    for col in bin_cols:
        df[col] = df[col].fillna(0).astype(int)

    # Drop duplicates
    df.drop_duplicates(subset="CustomerID", inplace=True)

    st.write("✅ Data cleaned successfully!")
    st.dataframe(df.head())

    # -------------------------------
    # BASIC METRICS
    # -------------------------------
    st.subheader("📊 Key Business Metrics")

    avg_cac = df["CAC"].mean()
    avg_clv = df["CLV"].mean()
    avg_roi = (df["CLV"] - df["CAC"]).mean()
    retention_rate = (df["RepeatPurchase"].sum() / len(df)) * 100

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Average CAC (₹)", f"{avg_cac:,.2f}")
    col2.metric("Average CLV (₹)", f"{avg_clv:,.2f}")
    col3.metric("Average ROI (₹)", f"{avg_roi:,.2f}")
    col4.metric("Repeat Purchase Rate", f"{retention_rate:.1f}%")

    # -------------------------------
    # ROI BY ACQUISITION CHANNEL
    # -------------------------------
    st.subheader("💰 ROI by Acquisition Channel")

    df["ROI"] = df["CLV"] - df["CAC"]
    roi_summary = (
        df.groupby("AcquisitionChannel")[["CAC", "CLV", "ROI"]]
        .mean()
        .sort_values("ROI", ascending=False)
        .reset_index()
    )

    fig = px.bar(
        roi_summary,
        x="AcquisitionChannel",
        y="ROI",
        color="ROI",
        title="Average ROI per Channel (CLV - CAC)",
        color_continuous_scale="Viridis"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(roi_summary)

    # -------------------------------
    # CONVERSION FUNNEL
    # -------------------------------
    st.subheader("🔁 Conversion Funnel by Channel")

    funnel_data = []
    for ch, group in df.groupby("AcquisitionChannel"):
        visits = group["VisitsToWebsite"].sum()
        signups = group["Signup"].sum()
        firsts = group["FirstPurchase"].sum()
        repeats = group["RepeatPurchase"].sum()
        funnel_data.append({
            "Channel": ch,
            "Visits": visits,
            "Signups": signups,
            "FirstPurchases": firsts,
            "RepeatPurchases": repeats,
            "Visit→Signup %": round((signups / visits) * 100, 2) if visits else 0,
            "Signup→First %": round((firsts / signups) * 100, 2) if signups else 0,
            "First→Repeat %": round((repeats / firsts) * 100, 2) if firsts else 0
        })

    funnel_df = pd.DataFrame(funnel_data)
    st.dataframe(funnel_df)

    fig_funnel = px.bar(
        funnel_df,
        x="Channel",
        y=["Visit→Signup %", "Signup→First %", "First→Repeat %"],
        barmode="group",
        title="Conversion Funnel Rates per Channel"
    )
    st.plotly_chart(fig_funnel, use_container_width=True)

    # -------------------------------
    # PROFITABILITY ANALYSIS
    # -------------------------------
    st.subheader("📈 Profitability Factors")

    corr = df[["CAC", "CLV", "EngagementRate", "VisitsToWebsite", "RepeatPurchase"]].corr()
    st.dataframe(corr.style.background_gradient(cmap="Greens"))

    fig_corr = px.imshow(
        corr,
        text_auto=True,
        title="Correlation Heatmap: Profitability Drivers",
        color_continuous_scale="Greens"
    )
    st.plotly_chart(fig_corr, use_container_width=True)

    # -------------------------------
    # STRATEGY RECOMMENDATIONS
    # -------------------------------
    st.subheader("🚀 Strategy Recommendations")

    best_channel = roi_summary.iloc[0]["AcquisitionChannel"]
    st.markdown(f"""
    **Insights:**
    - Best ROI channel: 🏆 **{best_channel}**
    - Instagram dependency is high — diversify into **Organic Search**, **Email**, and **Referral**.
    - CAC is driven up by influencer spend; shift towards community and UGC-based growth.
    - Retention can be improved via **personalized skincare routines** and **loyalty programs**.
    
    **Recommended Next Steps:**
    1. Launch **Referral and Loyalty** programs to reduce CAC and boost retention.
    2. Build **SEO-rich skincare content** to capture organic users.
    3. Create an **AI-powered skin quiz** to personalize first purchases.
    4. Use **A/B testing** to optimize landing page conversion rates.
    """)

else:
    st.info("👆 Upload the provided dataset CSV to get started.")
