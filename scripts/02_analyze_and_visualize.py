"""
Caso de estudio Cyclistic: analisis descriptivo y visualizaciones.
Lee el parquet limpio generado por 01_clean_and_process.py.
"""
import os

import matplotlib.pyplot as plt
import pandas as pd

BASE = os.path.dirname(__file__)
SUMMARY_DIR = os.path.join(BASE, "..", "output", "summary")
FIG_DIR = os.path.join(BASE, "..", "output", "figures")
PARQUET = os.path.join(SUMMARY_DIR, "trips_clean.parquet")

DAY_ORDER = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
MONTH_ORDER = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May"]

COLORS = {"member": "#1f77b4", "casual": "#ff7f0e"}


def save_fig(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  guardado {name}")


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    df = pd.read_parquet(PARQUET)
    print(f"Filas cargadas: {len(df):,}")

    # --- 1. Resumen general por tipo de usuario ---
    overall = df.groupby("member_casual")["ride_length_min"].agg(
        ["count", "mean", "median", "max", "min", "std"]
    ).round(2)
    overall.to_csv(os.path.join(SUMMARY_DIR, "01_overall_by_user_type.csv"))
    print("\n=== Resumen general por tipo de usuario ===")
    print(overall)

    share = df["member_casual"].value_counts(normalize=True).mul(100).round(1)
    print("\n=== % de viajes por tipo de usuario ===")
    print(share)

    # --- 2. Duracion promedio y conteo por dia de la semana ---
    by_day = df.groupby(["day_of_week_name", "member_casual"], observed=True).agg(
        avg_ride_length=("ride_length_min", "mean"),
        ride_count=("ride_id", "count"),
    ).reset_index()
    by_day["day_of_week_name"] = pd.Categorical(by_day["day_of_week_name"], categories=DAY_ORDER, ordered=True)
    by_day = by_day.sort_values("day_of_week_name")
    by_day.to_csv(os.path.join(SUMMARY_DIR, "02_by_day_of_week.csv"), index=False)
    print("\n=== Por dia de la semana ===")
    print(by_day)

    # --- 3. Estacionalidad mensual ---
    by_month = df.groupby(["month_name", "member_casual"], observed=True).agg(
        avg_ride_length=("ride_length_min", "mean"),
        ride_count=("ride_id", "count"),
    ).reset_index()
    by_month["month_name"] = pd.Categorical(by_month["month_name"], categories=MONTH_ORDER, ordered=True)
    by_month = by_month.sort_values("month_name")
    by_month.to_csv(os.path.join(SUMMARY_DIR, "03_by_month.csv"), index=False)

    # --- 4. Hora del dia ---
    by_hour = df.groupby(["hour", "member_casual"], observed=True)["ride_id"].count().reset_index(name="ride_count")
    by_hour.to_csv(os.path.join(SUMMARY_DIR, "04_by_hour.csv"), index=False)

    # --- 5. Tipo de bici ---
    by_bike = df.groupby(["rideable_type", "member_casual"], observed=True)["ride_id"].count().reset_index(name="ride_count")
    by_bike.to_csv(os.path.join(SUMMARY_DIR, "05_by_rideable_type.csv"), index=False)
    print("\n=== Tipo de bici ===")
    print(by_bike)

    # --- 6. Top estaciones de salida para casual ---
    top_casual_stations = (
        df[df["member_casual"] == "casual"]["start_station_name"]
        .value_counts()
        .head(10)
        .reset_index()
    )
    top_casual_stations.columns = ["start_station_name", "ride_count"]
    top_casual_stations.to_csv(os.path.join(SUMMARY_DIR, "06_top_casual_stations.csv"), index=False)

    # ===================== VISUALIZACIONES =====================
    print("\nGenerando visualizaciones...")

    # Fig 1: duracion promedio por tipo de usuario
    fig, ax = plt.subplots(figsize=(5, 4))
    overall["mean"].reindex(["member", "casual"]).plot(
        kind="bar", ax=ax, color=[COLORS["member"], COLORS["casual"]]
    )
    ax.set_title("Duracion promedio de viaje por tipo de usuario")
    ax.set_xlabel("")
    ax.set_ylabel("Minutos promedio")
    ax.set_xticklabels(["Miembro anual", "Casual"], rotation=0)
    save_fig(fig, "fig1_avg_duration_by_user_type.png")

    # Fig 2: numero de viajes por dia de la semana
    pivot_count = by_day.pivot(index="day_of_week_name", columns="member_casual", values="ride_count")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    pivot_count.plot(kind="bar", ax=ax, color=[COLORS["casual"], COLORS["member"]])
    ax.set_title("Numero de viajes por dia de la semana")
    ax.set_xlabel("")
    ax.set_ylabel("Numero de viajes")
    ax.legend(["Casual", "Miembro anual"])
    plt.xticks(rotation=30, ha="right")
    save_fig(fig, "fig2_rides_by_day_of_week.png")

    # Fig 3: duracion promedio por dia de la semana
    pivot_dur = by_day.pivot(index="day_of_week_name", columns="member_casual", values="avg_ride_length")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    pivot_dur.plot(kind="bar", ax=ax, color=[COLORS["casual"], COLORS["member"]])
    ax.set_title("Duracion promedio de viaje por dia de la semana")
    ax.set_xlabel("")
    ax.set_ylabel("Minutos promedio")
    ax.legend(["Casual", "Miembro anual"])
    plt.xticks(rotation=30, ha="right")
    save_fig(fig, "fig3_avg_duration_by_day_of_week.png")

    # Fig 4: estacionalidad - viajes por mes
    pivot_month = by_month.pivot(index="month_name", columns="member_casual", values="ride_count")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    pivot_month.plot(kind="line", marker="o", ax=ax, color=[COLORS["casual"], COLORS["member"]])
    ax.set_title("Estacionalidad: viajes por mes (jun 2025 - may 2026)")
    ax.set_xlabel("")
    ax.set_ylabel("Numero de viajes")
    ax.legend(["Casual", "Miembro anual"])
    save_fig(fig, "fig4_seasonality_by_month.png")

    # Fig 5: viajes por hora del dia
    pivot_hour = by_hour.pivot(index="hour", columns="member_casual", values="ride_count")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    pivot_hour.plot(kind="line", marker="o", ax=ax, color=[COLORS["casual"], COLORS["member"]])
    ax.set_title("Viajes por hora del dia")
    ax.set_xlabel("Hora")
    ax.set_ylabel("Numero de viajes")
    ax.legend(["Casual", "Miembro anual"])
    ax.set_xticks(range(0, 24, 2))
    save_fig(fig, "fig5_rides_by_hour.png")

    # Fig 6: tipo de bici usada
    pivot_bike = by_bike.pivot(index="rideable_type", columns="member_casual", values="ride_count")
    fig, ax = plt.subplots(figsize=(6, 4.5))
    pivot_bike.plot(kind="bar", ax=ax, color=[COLORS["casual"], COLORS["member"]])
    ax.set_title("Tipo de bicicleta usada por tipo de usuario")
    ax.set_xlabel("")
    ax.set_ylabel("Numero de viajes")
    ax.legend(["Casual", "Miembro anual"])
    plt.xticks(rotation=0)
    save_fig(fig, "fig6_rides_by_bike_type.png")

    print("\nListo. Resultados en output/summary y output/figures")


if __name__ == "__main__":
    main()
