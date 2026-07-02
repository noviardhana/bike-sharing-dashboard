import streamlit as st
import pandas as pd
import plotly.express as px
import os

# =========================================================
# CONFIG
# =========================================================
st.set_page_config(
    page_title="Bike Sharing Dashboard",
    page_icon="🚲",
    layout="wide"
)

BASE_DIR = os.path.dirname(__file__)

# =========================================================
# LOAD DATA
# =========================================================
@st.cache_data
def load_data():
    day_df = pd.read_csv(os.path.join(BASE_DIR, "day_data.csv"))
    hour_df = pd.read_csv(os.path.join(BASE_DIR, "hour_data.csv"))

    day_df["dteday"] = pd.to_datetime(day_df["dteday"])
    hour_df["dteday"] = pd.to_datetime(hour_df["dteday"])

    return day_df, hour_df

day_df_raw, hour_df_raw = load_data()

# =========================================================
# SIDEBAR - FILTER
# =========================================================
st.sidebar.header("🔎 Filter")

start = st.sidebar.date_input(
    "Start Date",
    day_df_raw["dteday"].min(),
    min_value=day_df_raw["dteday"].min(),
    max_value=day_df_raw["dteday"].max()
)

end = st.sidebar.date_input(
    "End Date",
    day_df_raw["dteday"].max(),
    min_value=day_df_raw["dteday"].min(),
    max_value=day_df_raw["dteday"].max()
)

if start > end:
    st.sidebar.error("Start Date tidak boleh lebih besar dari End Date.")
    st.stop()

start_ts, end_ts = pd.to_datetime(start), pd.to_datetime(end)

day_df = day_df_raw[
    (day_df_raw["dteday"] >= start_ts) & (day_df_raw["dteday"] <= end_ts)
].copy()

hour_df = hour_df_raw[
    (hour_df_raw["dteday"] >= start_ts) & (hour_df_raw["dteday"] <= end_ts)
].copy()

if day_df.empty or hour_df.empty:
    st.warning("Tidak ada data pada rentang tanggal yang dipilih.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.caption("Data: Bike Sharing Dataset (2011–2012)")

# =========================================================
# HEADER
# =========================================================
st.title("🚲 Bike Sharing Dashboard")
st.caption("Analisis Penggunaan Bike Sharing (2011–2012)")

# =========================================================
# KPI METRICS
# =========================================================
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Rental", f"{day_df['cnt'].sum():,.0f}")
col2.metric("Rata-rata Rental", f"{day_df['cnt'].mean():.0f}")
col3.metric("Puncak Rental Harian", f"{day_df['cnt'].max():,.0f}")

peak_hour = hour_df.groupby("hr")["cnt"].mean().idxmax()
col4.metric("Jam Puncak", f"{peak_hour}:00")

with st.expander("💡 Insight", expanded=True):
    st.markdown(
        """
- Permintaan meningkat signifikan pada tahun 2012 dibandingkan 2011.
- Autumn dan Summer memiliki rata-rata penyewaan tertinggi.
- Hari kerja memiliki dua jam sibuk (08.00 dan 17.00), sedangkan akhir pekan mencapai puncak sekitar pukul 13.00.
"""
    )

st.markdown("---")

# =========================================================
# TABS
# =========================================================
tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Tren Waktu", "🍂 Musim & Cuaca", "🕒 Pola Per Jam", "🗂️ Data"]
)

# ---------------------------------------------------------
# TAB 1 - TREND (daily trend + monthly trend)
# ---------------------------------------------------------
with tab1:

    # ---- Daily trend with moving average & season shading ----
    day_plot = day_df.sort_values("dteday").copy()
    day_plot["Rolling Avg (30 Hari)"] = day_plot["cnt"].rolling(window=30).mean()

    fig_trend = px.line(
        day_plot,
        x="dteday",
        y=["cnt", "Rolling Avg (30 Hari)"],
        title="Tren Penyewaan Bike Sharing dengan Moving Average",
        labels={"value": "Jumlah Penyewaan", "dteday": "Tanggal", "variable": ""}
    )

    fig_trend.update_layout(
        template="plotly_white",
        hovermode="x unified",
        legend_title="",
        title_x=0.5
    )

    fig_trend.update_xaxes(
        rangeslider_visible=True,
        rangeselector=dict(
            buttons=[
                dict(count=1, label="1M", step="month", stepmode="backward"),
                dict(count=3, label="3M", step="month", stepmode="backward"),
                dict(count=6, label="6M", step="month", stepmode="backward"),
                dict(count=1, label="1Y", step="year", stepmode="backward"),
                dict(step="all", label="All"),
            ]
        ),
    )

    season_info = {
        1: {"name": "🌸 Spring", "color": "lightgreen"},
        2: {"name": "☀️ Summer", "color": "khaki"},
        3: {"name": "🍂 Autumn", "color": "moccasin"},
        4: {"name": "❄️ Winter", "color": "lightblue"},
    }

    if "season" in day_plot.columns:
        for season, info in season_info.items():
            season_df = day_plot[day_plot["season"] == season]
            if season_df.empty:
                continue

            groups = (
                season_df["dteday"].diff().dt.days.fillna(1).gt(1).cumsum()
            )

            for _, group in season_df.groupby(groups):
                seg_start = group["dteday"].min()
                seg_end = group["dteday"].max()
                middle = seg_start + (seg_end - seg_start) / 2

                fig_trend.add_vrect(
                    x0=seg_start,
                    x1=seg_end,
                    fillcolor=info["color"],
                    opacity=0.18,
                    line_width=0,
                    layer="below",
                )

                fig_trend.add_annotation(
                    x=middle,
                    y=1.03,
                    yref="paper",
                    text=info["name"],
                    showarrow=False,
                    font=dict(size=12, color="black"),
                )

    st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("")

    # ---- Monthly average trend ----
    monthly = day_df.groupby(["yr", "mnth"])["cnt"].mean().reset_index()
    monthly["Tahun"] = monthly["yr"].map({0: "2011", 1: "2012"})
    monthly["Periode"] = (
        monthly["mnth"].astype(str).str.zfill(2) + "-" + monthly["Tahun"]
    )
    monthly = monthly.sort_values(["yr", "mnth"])

    fig_month = px.line(
        monthly,
        x="Periode",
        y="cnt",
        markers=True,
        title="Rata-rata Penyewaan Bike Sharing per Bulan",
        labels={"cnt": "Rata-rata Penyewaan", "Periode": "Periode"},
    )

    if not monthly.empty:
        min_row = monthly.loc[monthly["cnt"].idxmin()]
        fig_month.add_annotation(
            x=min_row["Periode"], y=min_row["cnt"],
            text="📉 Titik terendah", showarrow=True, arrowhead=2,
            ax=-40, ay=40, bgcolor="white",
        )

        max_row = monthly.loc[monthly["cnt"].idxmax()]
        fig_month.add_annotation(
            x=max_row["Periode"], y=max_row["cnt"],
            text="🏆 Puncak penyewaan", showarrow=True, arrowhead=2,
            ax=30, ay=-50, bgcolor="gold",
        )

        if "03-2012" in monthly["Periode"].values:
            fig_month.add_annotation(
                x="03-2012",
                y=monthly.loc[monthly["Periode"] == "03-2012", "cnt"].iloc[0],
                text="Mulai memasuki musim dengan\npermintaan tinggi",
                showarrow=True, arrowhead=2, ax=70, ay=-60, bgcolor="lightgreen",
            )

        if "11-2012" in monthly["Periode"].values:
            fig_month.add_annotation(
                x="11-2012",
                y=monthly.loc[monthly["Periode"] == "11-2012", "cnt"].iloc[0],
                text="Permintaan mulai menurun\nmemasuki musim dingin",
                showarrow=True, arrowhead=2, ax=-80, ay=40, bgcolor="lightblue",
            )

        fig_month.add_vline(x=11.5, line_dash="dash", line_color="gray", opacity=0.5)
        fig_month.add_annotation(
            x=11.5, y=max(monthly["cnt"]) + 300, text="<b>2012</b>", showarrow=False
        )

    fig_month.update_layout(template="plotly_white", title_x=0.5)

    st.plotly_chart(fig_month, use_container_width=True)

# ---------------------------------------------------------
# TAB 2 - SEASON & WEATHER
# ---------------------------------------------------------
with tab2:

    col_left, col_right = st.columns(2)

    with col_left:
        season_map = {1: "Spring", 2: "Summer", 3: "Autumn", 4: "Winter"}
        season_avg = day_df.groupby("season", as_index=False)["cnt"].mean()
        season_avg["season"] = season_avg["season"].map(season_map)

        fig_season = px.bar(
            season_avg,
            x="season",
            y="cnt",
            color="cnt",
            text_auto=".0f",
            color_continuous_scale="Viridis",
            title="Rata-rata Penyewaan Berdasarkan Musim",
            labels={"season": "Musim", "cnt": "Rata-rata Penyewaan"},
        )
        fig_season.update_traces(
            hovertemplate="<b>%{x}</b><br>Rata-rata Penyewaan: %{y:.0f}<extra></extra>"
        )
        fig_season.update_layout(
            template="plotly_white", title_x=0.5, coloraxis_showscale=False
        )
        st.plotly_chart(fig_season, use_container_width=True)

    with col_right:
        weather_map = {1: "Clear", 2: "Mist", 3: "Light Rain / Snow"}
        weather_avg = day_df.groupby("weathersit", as_index=False)["cnt"].mean()
        weather_avg["weathersit"] = weather_avg["weathersit"].map(weather_map)

        fig_weather = px.bar(
            weather_avg,
            x="weathersit",
            y="cnt",
            color="cnt",
            text_auto=".0f",
            color_continuous_scale="RdYlGn",
            title="Rata-rata Penyewaan Berdasarkan Kondisi Cuaca",
            labels={"weathersit": "Kondisi Cuaca", "cnt": "Rata-rata Penyewaan"},
        )
        fig_weather.update_traces(
            hovertemplate="<b>%{x}</b><br>Rata-rata Penyewaan: %{y:.0f}<extra></extra>"
        )
        fig_weather.update_layout(
            template="plotly_white", title_x=0.5, coloraxis_showscale=False
        )
        st.plotly_chart(fig_weather, use_container_width=True)

# ---------------------------------------------------------
# TAB 3 - HOURLY PATTERN
# ---------------------------------------------------------
with tab3:

    hour_plot = hour_df.copy()
    hour_plot["Tipe Hari"] = hour_plot["workingday"].map(
        {0: "Weekend / Holiday", 1: "Working Day"}
    )

    hour_labels = {
        0: "12 AM", 1: "1 AM", 2: "2 AM", 3: "3 AM",
        4: "4 AM", 5: "5 AM", 6: "6 AM", 7: "7 AM",
        8: "8 AM", 9: "9 AM", 10: "10 AM", 11: "11 AM",
        12: "12 PM", 13: "1 PM", 14: "2 PM", 15: "3 PM",
        16: "4 PM", 17: "5 PM", 18: "6 PM", 19: "7 PM",
        20: "8 PM", 21: "9 PM", 22: "10 PM", 23: "11 PM",
    }

    hour_avg = (
        hour_plot.groupby(["hr", "Tipe Hari"], as_index=False)["cnt"].mean()
    )
    hour_avg["Jam"] = hour_avg["hr"].map(hour_labels)

    fig_hour = px.line(
        hour_avg,
        x="hr",
        y="cnt",
        color="Tipe Hari",
        markers=True,
        title="Pola Penyewaan Bike Sharing Berdasarkan Jam",
        labels={"hr": "Jam", "cnt": "Rata-rata Penyewaan", "Tipe Hari": ""},
        color_discrete_map={
            "Working Day": "#1f77b4",
            "Weekend / Holiday": "#ff7f0e",
        },
    )

    fig_hour.update_traces(
        line=dict(width=3),
        marker=dict(size=7),
        hovertemplate=(
            "<b>%{fullData.name}</b><br>"
            "Jam: %{customdata}<br>"
            "Rata-rata Penyewaan: %{y:.0f}<extra></extra>"
        ),
        customdata=hour_avg["Jam"],
    )

    fig_hour.update_layout(
        template="plotly_white",
        title_x=0.5,
        hovermode="x unified",
        legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center"),
    )

    fig_hour.update_xaxes(
        tickmode="array",
        tickvals=list(hour_labels.keys()),
        ticktext=list(hour_labels.values()),
        tickangle=-45,
        rangeslider_visible=True,
        rangeselector=dict(
            buttons=[
                dict(count=6, label="6H", step="hour", stepmode="backward"),
                dict(count=12, label="12H", step="hour", stepmode="backward"),
                dict(step="all", label="24H"),
            ]
        ),
    )

    for day_type in hour_avg["Tipe Hari"].unique():
        peak = (
            hour_avg[hour_avg["Tipe Hari"] == day_type]
            .sort_values("cnt", ascending=False)
            .iloc[0]
        )

        fig_hour.add_annotation(
            x=peak["hr"],
            y=peak["cnt"],
            text=f"Peak<br>{hour_labels[peak['hr']]}",
            showarrow=True,
            arrowhead=2,
            ax=0,
            ay=-45,
            bgcolor="rgba(255,255,255,0.8)",
        )

    st.plotly_chart(fig_hour, use_container_width=True)

# ---------------------------------------------------------
# TAB 4 - RAW DATA
# ---------------------------------------------------------
with tab4:
    st.subheader("Data Harian (day_data.csv)")
    st.dataframe(day_df, use_container_width=True)

    st.subheader("Data Per Jam (hour_data.csv)")
    st.dataframe(hour_df, use_container_width=True)

    st.download_button(
        "⬇️ Download Data Harian (Filtered)",
        day_df.to_csv(index=False).encode("utf-8"),
        file_name="day_data_filtered.csv",
        mime="text/csv",
    )
    st.download_button(
        "⬇️ Download Data Per Jam (Filtered)",
        hour_df.to_csv(index=False).encode("utf-8"),
        file_name="hour_data_filtered.csv",
        mime="text/csv",
    )