import streamlit as st
# ------------------------
# PAGE
# ------------------------

st.set_page_config(
    page_title="Smart Waste Management",
    layout="wide"
)

st.title("🗑 Smart Waste Management Dashboard")
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

from streamlit_autorefresh import st_autorefresh

from database import create_database
from simulation import generate_readings
from prediction import predict_fill
from report_generator import create_report
import folium
from route_optimizer import optimize_route
from map_data import DEPOT
from streamlit_folium import st_folium
from route_optimizer import (
    optimize_route,
    route_distance
)
from map_data import BIN_LOCATIONS
from login import login

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    login()
    st.stop()
st.sidebar.success(
    f"Welcome {st.session_state.user}"
)
import datetime
import os

os.makedirs(
    "logs",
    exist_ok=True
)
def write_log(message):
    
    with open(
        "logs/activity.log",
        "a"
    ) as f:

        f.write(
            f"{datetime.datetime.now()} : {message}\n"
        )
# ------------------------
# INITIALIZATION
# ------------------------

create_database()

st_autorefresh(
    interval=5000,
    key="refresh"
)

generate_readings()

DB_PATH = "data/waste.db"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql(
    "SELECT * FROM waste_data",
    conn
)

conn.close()


# ------------------------
# SIDEBAR
# ------------------------

selected_bin = st.sidebar.selectbox(
    "Select Bin",
    [
        "Bin-1",
        "Bin-2",
        "Bin-3",
        "Bin-4",
        "Bin-5"
    ]
)

if st.sidebar.button("Generate PDF Report"):

    create_report()

    st.sidebar.success(
        "Report Saved in reports/"
    )

# ------------------------
# BIN DATA
# ------------------------

bin_df = df[
    df["bin_id"] == selected_bin
]

if bin_df.empty:
    st.warning("No data available")
    st.stop()

latest = bin_df.iloc[-1]

# ------------------------
# METRICS
# ------------------------
c1,c2,c3,c4,c5,c6 = st.columns(6)

c1.metric(
    "Fill %",
    f"{latest['fill_percentage']}%"
)

c2.metric(
    "Temp",
    f"{latest['temperature']} °C"
)

c3.metric(
    "Humidity",
    f"{latest['humidity']} %"
)

c4.metric(
    "Gas",
    f"{latest['gas_level']}"
)

c5.metric(
    "Health",
    f"{latest['health_score']}"
)

c6.metric(
    "Risk",
    latest['risk_level']
)
st.subheader(
    "Municipal Operations"
)
latest_bins = df.groupby("bin_id").tail(1)

critical_bins = len(
    latest_bins[
        latest_bins["risk_level"]=="Critical"
    ]
)

m1,m2,m3,m4 = st.columns(4)

m1.metric(
    "Total Bins",
    len(latest_bins)
)

m2.metric(
    "Critical Bins",
    critical_bins
)

m3.metric(
    "Active Trucks",
    2
)

m4.metric(
    "Efficiency",
    "92%"
)
# ------------------------
# ALERTS
# ------------------------

if latest["fill_percentage"] >= 80:

    st.error(
        "⚠ Waste Collection Required"
    )
# ------------------------
# GAUGE
# ------------------------

gauge = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=latest["fill_percentage"],
        title={"text": selected_bin},
        gauge={
            "axis": {
                "range": [0, 100]
            }
        }
    )
)

st.plotly_chart(
    gauge,
    use_container_width=True
)
import plotly.graph_objects as go

health_fig = go.Figure(
    go.Indicator(
        mode="gauge+number",
        value=latest["health_score"],
        title={"text":"Bin Health Score"},
        gauge={
            "axis":{"range":[0,100]}
        }
    )
)

st.plotly_chart(
    health_fig,
    use_container_width=True
)
# ------------------------
# BIN VISUAL
# ------------------------

fill = int(
    latest["fill_percentage"]
)

st.subheader("Animated Bin")

st.progress(fill)
# ------------------------
# PREDICTION
# ------------------------

prediction = predict_fill(
    selected_bin
)

st.subheader(
    "AI Predicted Next Fill %"
)

st.info(prediction)

# ------------------------
# TREND
# ------------------------

st.subheader(
    "Fill Trend"
)

fig = px.line(
    bin_df,
    x="timestamp",
    y="fill_percentage"
)

st.plotly_chart(
    fig,
    use_container_width=True
)
# ------------------------
# SMART CITY OVERVIEW
# ------------------------

st.subheader(
    "All Bins"
)

latest_bins = (
    df.groupby("bin_id")
    .tail(1)
)

st.dataframe(latest_bins)
st.subheader("🚨 Collection Required")

full_bins = latest_bins[
    latest_bins["fill_percentage"] >= 80
]

if len(full_bins) > 0:

    st.dataframe(
        full_bins[
            [
                "bin_id",
                "fill_percentage",
                "status"
            ]
        ]
    )

else:

    st.success(
        "No bins require collection"
    )
st.subheader(
    "City Risk Overview"
)

critical_bins = len(
    latest_bins[
        latest_bins["risk_level"]
        == "Critical"
    ]
)

high_bins = len(
    latest_bins[
        latest_bins["risk_level"]
        == "High"
    ]
)

normal_bins = len(
    latest_bins[
        latest_bins["risk_level"]
        == "Normal"
    ]
)

r1,r2,r3 = st.columns(3)

r1.error(
    f"Critical : {critical_bins}"
)

r2.warning(
    f"High : {high_bins}"
)

r3.success(
    f"Normal : {normal_bins}"
)
st.subheader("🚛 Collection Priority")

priority = latest_bins.sort_values(
    by="fill_percentage",
    ascending=False
)

st.dataframe(
    priority[
        [
            "bin_id",
            "fill_percentage",
            "status"
        ]
    ]
)
full_bin_data = []

for _, row in full_bins.iterrows():

    lat, lon = BIN_LOCATIONS[row["bin_id"]]

    full_bin_data.append({
        "bin_id": row["bin_id"],
        "lat": lat,
        "lon": lon,
        "fill": row["fill_percentage"]
    })
optimized_route = optimize_route(
    full_bin_data
)
st.subheader("🚛 Optimized Collection Route")

if len(optimized_route) > 0:

    route_df = []

    for i, item in enumerate(
        optimized_route,
        start=1
    ):

        route_df.append({
            "Stop": i,
            "Bin": item["bin_id"],
            "Fill %": item["fill"]
        })

    st.dataframe(route_df)

else:

    st.success(
        "No collection required"
    )
st.subheader("🗺 Collection Route Map")

route_map = folium.Map(
    location=DEPOT,
    zoom_start=14
)

folium.Marker(
    DEPOT,
    popup="Depot",
    icon=folium.Icon(
        color="blue"
    )
).add_to(route_map)
st.subheader("🗺 Collection Route Map")

route_map = folium.Map(
    location=DEPOT,
    zoom_start=14
)

folium.Marker(
    DEPOT,
    popup="Depot",
    icon=folium.Icon(
        color="blue"
    )
).add_to(route_map)
route_points = [DEPOT]

for stop in optimized_route:

    route_points.append(
        [stop["lat"], stop["lon"]]
    )

    folium.Marker(
        [stop["lat"], stop["lon"]],
        popup=stop["bin_id"],
        icon=folium.Icon(
            color="red"
        )
    ).add_to(route_map)

folium.PolyLine(
    route_points,
    weight=5
).add_to(route_map)

st_folium(
    route_map,
    width=1200,
    height=500
)
if len(optimized_route) > 1:
    
    total_distance = route_distance(
        optimized_route
    )

else:

    total_distance = 0

st.subheader("📊 Route Analytics")

r1, r2, r3 = st.columns(3)

r1.metric(
    "Bins To Collect",
    len(optimized_route)
)

r2.metric(
    "Route Distance",
    total_distance
)

fuel_cost = round(
    total_distance * 25,
    2
)

r3.metric(
    "Estimated Cost ₹",
    fuel_cost
)
st.subheader(
    "📅 Collection Schedule"
)

if len(optimized_route) > 0:

    st.warning(
        "Collection Required Today"
    )
# ------------------------
# ANALYTICS
# ------------------------

st.subheader(
    "Analytics"
)

a1, a2, a3 = st.columns(3)

a1.metric(
    "Total Records",
    len(df)
)

a2.metric(
    "Total Alerts",
    len(
        df[
            df["alert"] == "YES"
        ]
    )
)

a3.metric(
    "Average Fill %",
    round(
        df["fill_percentage"].mean(),
        2
    )
)
st.subheader(
    "Sensor Analytics"
)

col1,col2 = st.columns(2)

with col1:

    fig1 = px.line(
        bin_df,
        x="timestamp",
        y="temperature",
        title="Temperature Trend"
    )

    st.plotly_chart(
        fig1,
        use_container_width=True
    )

with col2:

    fig2 = px.line(
        bin_df,
        x="timestamp",
        y="gas_level",
        title="Gas Trend"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )
st.subheader(
    "Truck Fleet"
)

fleet = {
    "Truck-1":"Available",
    "Truck-2":"Collecting",
    "Truck-3":"Maintenance"
}
fleet_df = pd.DataFrame(
    fleet.items(),
    columns=[
        "Truck",
        "Status"
    ]
)

st.dataframe(fleet_df)
status_count = (
    latest_bins["status"]
    .value_counts()
)

fig = px.pie(
    values=status_count.values,
    names=status_count.index,
    title="Waste Status Distribution"
)

st.plotly_chart(
    fig,
    use_container_width=True
)
# --------------------------------
# SMART CITY MAP
# --------------------------------

st.subheader("🗺 Smart City Bin Map")

city_map = folium.Map(
    location=[28.4595, 77.0266],
    zoom_start=14
)

latest_bins = (
    df.groupby("bin_id")
    .tail(1)
)

for _, row in latest_bins.iterrows():

    lat, lon = BIN_LOCATIONS[row["bin_id"]]

    fill = row["fill_percentage"]

    if fill < 40:
        color = "green"

    elif fill < 80:
        color = "orange"

    else:
        color = "red"

    popup = f"""
    <b>{row['bin_id']}</b><br>
    Fill: {fill}%<br>
    Status: {row['status']}<br>
    Alert: {row['alert']}
    """

    folium.Marker(
        location=[lat, lon],
        popup=popup,
        icon=folium.Icon(
            color=color
        )
    ).add_to(city_map)

st_folium(
    city_map,
    width=1200,
    height=500
)
st.subheader("🏙 Smart City Overview")

green_bins = len(
    latest_bins[
        latest_bins["fill_percentage"] < 40
    ]
)

yellow_bins = len(
    latest_bins[
        (latest_bins["fill_percentage"] >= 40)
        &
        (latest_bins["fill_percentage"] < 80)
    ]
)

red_bins = len(
    latest_bins[
        latest_bins["fill_percentage"] >= 80
    ]
)

c1, c2, c3 = st.columns(3)

c1.success(
    f"🟢 Empty Bins: {green_bins}"
)

c2.warning(
    f"🟡 Half Full Bins: {yellow_bins}"
)

c3.error(
    f"🔴 Full Bins: {red_bins}"
)
if latest["risk_level"]=="Critical":
    
    st.error(
        f"""
        🚨 CRITICAL BIN ALERT

        Bin: {selected_bin}

        Immediate Collection Required
        """
    )

elif latest["risk_level"]=="High":

    st.warning(
        "⚠ High Risk Bin"
    )

else:

    st.success(
        "✅ Normal"
    )
import os

os.makedirs(
    "exports",
    exist_ok=True
)
if st.sidebar.button(
    "Export Excel"
):

    latest_bins.to_excel(
        "exports/waste_data.xlsx",
        index=False
    )

    st.sidebar.success(
        "Excel Exported"
    )