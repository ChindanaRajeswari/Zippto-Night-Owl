
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto Night Owl Analytics")
st.markdown("### Late-night orders: Growth or Loss?")
st.caption("Business Performance Dashboard | Data Analyst Project")

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    orders = pd.read_csv("data/orders_classified.csv")
    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"], errors="coerce"
    )
    return orders

orders = load_data()

# ---------------- FILTERS ----------------
st.sidebar.header("Dashboard Filters")

cities = ["All"] + sorted(orders["city"].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

hour_band = st.sidebar.selectbox(
    "Select Time Period",
    ["All", "Night", "Day"]
)

filtered = orders.copy()

if selected_city != "All":
    filtered = filtered[filtered["city"] == selected_city]

if hour_band != "All":
    filtered = filtered[filtered["hour_band"] == hour_band]

# ---------------- KPI METRICS ----------------
total_orders = len(filtered)
total_gmv = filtered["gmv"].sum()
aov = filtered["gmv"].mean() if total_orders else 0

st.subheader("📊 Key Performance Indicators")

c1, c2, c3 = st.columns(3)
c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Gross GMV", f"₹{total_gmv:,.0f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")

# ---------------- NIGHT VS DAY ----------------
st.divider()
st.subheader("🌙 Night vs Day Performance")

band_summary = (
    filtered.groupby("hour_band")
    .agg(
        Orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        AOV=("gmv", "mean")
    )
    .reset_index()
)

if not band_summary.empty:
    fig1 = px.bar(
        band_summary,
        x="hour_band",
        y="Orders",
        color="hour_band",
        title="Orders: Night vs Day",
        text_auto=True
    )
    st.plotly_chart(fig1, width="stretch")

    st.dataframe(band_summary, width="stretch")

# ---------------- CITY ANALYSIS ----------------
st.divider()
st.subheader("🏙️ City-wise Performance")

city_summary = (
    filtered.groupby("city")
    .agg(
        Orders=("order_id", "count"),
        GMV=("gmv", "sum"),
        AOV=("gmv", "mean")
    )
    .reset_index()
    .sort_values("Orders", ascending=False)
)

fig2 = px.bar(
    city_summary,
    x="city",
    y="Orders",
    color="city",
    title="Delivered Orders by City",
    text_auto=True
)

st.plotly_chart(fig2, width="stretch")

# ---------------- HOURLY ANALYSIS ----------------
st.divider()
st.subheader("⏰ Hour-wise Order Trends")

hour_summary = (
    filtered.groupby("order_hour")
    .agg(Orders=("order_id", "count"))
    .reset_index()
    .sort_values("order_hour")
)

fig3 = px.line(
    hour_summary,
    x="order_hour",
    y="Orders",
    markers=True,
    title="Orders by Hour"
)

st.plotly_chart(fig3, width="stretch")

# ---------------- EXPERIMENT ANALYSIS ----------------
st.divider()
st.subheader("🧪 Free Delivery Experiment")

try:
    experiment = pd.read_csv("data/q12_experiment_summary.csv")

    st.dataframe(experiment, width="stretch")

    fig4 = px.bar(
        experiment,
        x="experiment_group",
        y="night_orders_per_user",
        color="experiment_group",
        title="Night Orders per Assigned User"
    )

    st.plotly_chart(fig4, width="stretch")

except FileNotFoundError:
    st.warning("Experiment summary file not found.")

# ---------- STATISTICAL TEST RESULTS ----------
st.divider()
st.header("Statistical Test Results")

try:
    stats = pd.read_csv("data/q12_statistical_tests.csv")

    st.write(
        "Control vs Free Delivery: "
        "statistical significance and confidence intervals"
    )

    st.dataframe(stats, width="stretch")

except FileNotFoundError:
    st.warning("Statistical test results file not found.")

# ---------- WEEKLY NOVELTY TREND ----------
st.divider()
st.header("Weekly Novelty Trend")

try:
    weekly = pd.read_csv("data/q12_weekly_novelty.csv")

    fig_weekly = px.line(
        weekly,
        x="week",
        y=["control", "free_delivery"],
        markers=True,
        title="Night Orders per Assigned User by Week"
    )

    fig_weekly.update_layout(
        xaxis_title="Experiment Week",
        yaxis_title="Night Orders per User",
        legend_title="Experiment Group"
    )

    st.plotly_chart(fig_weekly, width="stretch")

    st.subheader("Weekly Free Delivery Lift")
    st.dataframe(weekly, width="stretch")

except FileNotFoundError:
    st.warning("Weekly novelty data file not found.")
    
    

# ---------------- FOOTER ----------------
st.divider()
st.caption(
    "Zippto Night Owl | Built using Python, Pandas, Streamlit and Plotly"
)
