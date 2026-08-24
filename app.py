import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="EV Charging Analytics", page_icon="⚡", layout="wide")
sns.set_theme(style="whitegrid")

st.title("⚡ EV Charging Station Demand & Utilization Analysis")
st.write("Upload an EV charging-session CSV to explore demand, station utilization, energy use, costs, and peak-hour patterns.")

uploaded = st.file_uploader("Upload EV Charging CSV", type=["csv"])

if uploaded:
    df = pd.read_csv(uploaded)
    st.success(f"Loaded {len(df):,} rows and {len(df.columns):,} columns.")

    st.sidebar.header("Dataset")
    st.sidebar.write("Columns:", list(df.columns))

    date_col = st.sidebar.selectbox("Date column", [c for c in df.columns if "date" in c.lower()] or df.columns)
    station_col = st.sidebar.selectbox("Station column", [c for c in df.columns if "station" in c.lower()] or df.columns)
    energy_col = st.sidebar.selectbox("Energy column", [c for c in df.columns if "energy" in c.lower()] or df.columns)
    cost_col = st.sidebar.selectbox("Cost column", [c for c in df.columns if "cost" in c.lower()] or df.columns)

    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Charging Sessions", f"{len(df):,}")
    c2.metric("Total Energy", f"{pd.to_numeric(df[energy_col], errors='coerce').sum():,.2f}")
    c3.metric("Average Cost", f"{pd.to_numeric(df[cost_col], errors='coerce').mean():,.2f}")
    c4.metric("Stations", f"{df[station_col].nunique():,}")

    st.subheader("Data Preview")
    st.dataframe(df.head(20), use_container_width=True)

    st.subheader("Missing Values")
    missing = df.isnull().sum().sort_values(ascending=False)
    st.dataframe(missing[missing > 0].to_frame("Missing Values"), use_container_width=True)

    df["Hour"] = np.nan
    start_candidates = [c for c in df.columns if "start" in c.lower() and "time" in c.lower()]
    if start_candidates:
        start_col = start_candidates[0]
        df[start_col] = pd.to_datetime(df[start_col], errors="coerce")
        df["Hour"] = df[start_col].dt.hour

    tab1, tab2, tab3 = st.tabs(["Demand", "Stations", "Relationships"])

    with tab1:
        if df["Hour"].notna().any():
            hourly = df.groupby("Hour").size()
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(hourly.index, hourly.values, marker="o")
            ax.set_title("Charging Demand by Hour")
            ax.set_xlabel("Hour")
            ax.set_ylabel("Sessions")
            st.pyplot(fig)

        monthly = df.groupby(df[date_col].dt.to_period("M")).size()
        if len(monthly):
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(monthly.index.astype(str), monthly.values)
            ax.set_title("Monthly Charging Demand")
            ax.set_xlabel("Month")
            ax.set_ylabel("Sessions")
            ax.tick_params(axis="x", rotation=45)
            st.pyplot(fig)

    with tab2:
        station_usage = df.groupby(station_col).size().sort_values(ascending=False).head(10)
        fig, ax = plt.subplots(figsize=(10, 5))
        station_usage.sort_values().plot(kind="barh", ax=ax)
        ax.set_title("Top 10 Most Used Charging Stations")
        ax.set_xlabel("Sessions")
        st.pyplot(fig)

        st.write("Least-used stations")
        st.dataframe(df.groupby(station_col).size().sort_values().head(10).to_frame("Sessions"))

    with tab3:
        numeric = df.select_dtypes(include=np.number)
        if numeric.shape[1] >= 2:
            fig, ax = plt.subplots(figsize=(9, 6))
            sns.heatmap(numeric.corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
            ax.set_title("Numeric Feature Correlation")
            st.pyplot(fig)

        if energy_col in df.columns and cost_col in df.columns:
            plot_df = df[[energy_col, cost_col]].apply(pd.to_numeric, errors="coerce").dropna()
            fig, ax = plt.subplots(figsize=(9, 5))
            sns.scatterplot(data=plot_df, x=energy_col, y=cost_col, ax=ax)
            ax.set_title("Energy Consumption vs Charging Cost")
            st.pyplot(fig)

    st.subheader("Business Insights")
    top_station = df[station_col].value_counts().index[0] if not df.empty else "N/A"
    st.write(f"• Most-used station: **{top_station}**")
    st.write("• Use peak-hour and station-utilization patterns to plan charging capacity.")
    st.write("• Investigate underutilized stations before expanding infrastructure.")
    st.write("• Use historical demand patterns as features for future demand forecasting.")

else:
    st.info("Upload your EV charging CSV to start the analysis.")
    st.markdown("### Expected data")
    st.code("Station_ID, Date, Start_Time, End_Time, Energy_Consumed, Charging_Cost, Vehicle_Type")
