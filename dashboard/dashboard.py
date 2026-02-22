import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

st.set_page_config(page_title="Bike Sharing Dashboard", layout="wide")

BASE_DIR = os.path.dirname(__file__)

DAY_URL = os.path.join(BASE_DIR, "day.csv")
HOUR_URL = os.path.join(BASE_DIR, "hour.csv")

@st.cache_data
def load_data():
    day = pd.read_csv(DAY_URL)
    hour = pd.read_csv(HOUR_URL)

    day["dteday"] = pd.to_datetime(day["dteday"])
    hour["dteday"] = pd.to_datetime(hour["dteday"])

    hour["is_weekend"] = hour["weekday"].isin([0, 6])

    weather_map = {
        1: "Clear",
        2: "Mist/Cloudy",
        3: "Light Snow/Rain",
        4: "Heavy Rain/Snow"
    }

    hour["weathersit_label"] = hour["weathersit"].map(weather_map)

    return day, hour

day_df, hour_df = load_data()


st.sidebar.header("🔎 Filter Data")

min_date = day_df["dteday"].min().date()
max_date = day_df["dteday"].max().date()

date_range = st.sidebar.date_input(
    "Rentang Tanggal",
    (min_date, max_date)
)

start_date = pd.to_datetime(date_range[0])
end_date = pd.to_datetime(date_range[1])

day_type = st.sidebar.selectbox(
    "Tipe Hari",
    ["All", "Weekday", "Weekend"]
)

weather_options = st.sidebar.multiselect(
    "Kondisi Cuaca",
    options=hour_df["weathersit_label"].unique(),
    default=hour_df["weathersit_label"].unique()
)


filtered_day = day_df[
    (day_df["dteday"] >= start_date) &
    (day_df["dteday"] <= end_date)
]

filtered_hour = hour_df[
    (hour_df["dteday"] >= start_date) &
    (hour_df["dteday"] <= end_date)
]

if day_type == "Weekday":
    filtered_hour = filtered_hour[filtered_hour["is_weekend"] == False]
elif day_type == "Weekend":
    filtered_hour = filtered_hour[filtered_hour["is_weekend"] == True]

filtered_hour = filtered_hour[
    filtered_hour["weathersit_label"].isin(weather_options)
]

st.title("🚲 Bike Sharing Interactive Dashboard")
st.markdown("Analisis pola penyewaan sepeda berdasarkan waktu dan kondisi cuaca.")


total_cnt = int(filtered_day["cnt"].sum())
total_casual = int(filtered_day["casual"].sum())
total_registered = int(filtered_day["registered"].sum())

col1, col2, col3 = st.columns(3)

col1.metric("Total Penyewaan", total_cnt)
col2.metric("Total Casual", total_casual)
col3.metric("Total Registered", total_registered)

st.divider()


tab1, tab2 = st.tabs(["📈 Overview", "⏰ Hourly Pattern"])


with tab1:

    st.subheader("Trend Penyewaan Harian")

    daily_trend = (
        filtered_day.groupby("dteday")["cnt"]
        .sum()
        .reset_index()
    )

    fig1 = plt.figure()
    plt.plot(daily_trend["dteday"], daily_trend["cnt"])
    plt.xlabel("Tanggal")
    plt.ylabel("Total Penyewaan")
    plt.xticks(rotation=30)

    st.pyplot(fig1)


with tab2:

    st.subheader("Rata-rata Penyewaan per Jam")

    hourly_pattern = (
        filtered_hour.groupby("hr")["cnt"]
        .mean()
        .reset_index()
    )

    fig2 = plt.figure()
    plt.plot(hourly_pattern["hr"], hourly_pattern["cnt"])
    plt.xlabel("Jam")
    plt.ylabel("Rata-rata Penyewaan")
    plt.xticks(range(0, 24))

    st.pyplot(fig2)

    st.subheader("Pengaruh Cuaca terhadap Penyewaan")

    weather_summary = (
        filtered_hour.groupby("weathersit_label")["cnt"]
        .mean()
        .sort_values(ascending=False)
    )

    fig3 = plt.figure()
    plt.bar(weather_summary.index, weather_summary.values)
    plt.xticks(rotation=20)

    st.pyplot(fig3)