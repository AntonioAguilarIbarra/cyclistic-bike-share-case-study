"""
Caso de estudio Cyclistic: limpieza y procesamiento.
Junio 2025 - Mayo 2026, datos publicos de Divvy (Chicago).
"""
import glob
import os

import numpy as np
import pandas as pd

RAW_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw", "extracted")
SUMMARY_DIR = os.path.join(os.path.dirname(__file__), "..", "output", "summary")
PROCESSED_PARQUET = os.path.join(SUMMARY_DIR, "trips_clean.parquet")

DTYPES = {
    "ride_id": "string",
    "rideable_type": "category",
    "start_station_name": "string",
    "start_station_id": "string",
    "end_station_name": "string",
    "end_station_id": "string",
    "start_lat": "float32",
    "start_lng": "float32",
    "end_lat": "float32",
    "end_lng": "float32",
    "member_casual": "category",
}

DAY_NAMES = {1: "Sunday", 2: "Monday", 3: "Tuesday", 4: "Wednesday",
             5: "Thursday", 6: "Friday", 7: "Saturday"}
MONTH_NAMES = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
               7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}


def load_all_months() -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(RAW_DIR, "*.csv")))
    frames = []
    for f in files:
        df = pd.read_csv(
            f,
            dtype=DTYPES,
            parse_dates=["started_at", "ended_at"],
        )
        df["source_file"] = os.path.basename(f)
        frames.append(df)
        print(f"  loaded {os.path.basename(f)}: {len(df):,} rows")
    return pd.concat(frames, ignore_index=True)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    stats = {"rows_raw": len(df)}

    df["ride_length_min"] = (df["ended_at"] - df["started_at"]).dt.total_seconds() / 60
    df["day_of_week"] = df["started_at"].dt.dayofweek.map(lambda x: (x + 1) % 7 + 1)
    df["day_of_week_name"] = df["day_of_week"].map(DAY_NAMES)
    df["month"] = df["started_at"].dt.month
    df["month_name"] = df["month"].map(MONTH_NAMES)
    df["hour"] = df["started_at"].dt.hour

    dup_ids = df["ride_id"].duplicated().sum()
    stats["duplicate_ride_ids"] = int(dup_ids)
    df = df.drop_duplicates(subset="ride_id")

    null_mask = df[["started_at", "ended_at", "member_casual", "rideable_type"]].isna().any(axis=1)
    stats["rows_null_core_fields"] = int(null_mask.sum())
    df = df[~null_mask]

    negative_or_zero = df["ride_length_min"] <= 0
    stats["rows_negative_or_zero_length"] = int(negative_or_zero.sum())

    over_24h = df["ride_length_min"] > 24 * 60
    stats["rows_over_24h"] = int(over_24h.sum())

    bad_length = negative_or_zero | over_24h
    df = df[~bad_length]

    stats["rows_clean"] = len(df)
    stats["rows_removed_total"] = stats["rows_raw"] - stats["rows_clean"]
    stats["pct_removed"] = round(100 * stats["rows_removed_total"] / stats["rows_raw"], 2)

    return df.reset_index(drop=True), stats


def main():
    os.makedirs(SUMMARY_DIR, exist_ok=True)

    print("Cargando 12 archivos mensuales...")
    raw = load_all_months()

    print("Limpiando y transformando...")
    clean_df, stats = clean(raw)

    print("\n=== Resumen de limpieza ===")
    for k, v in stats.items():
        print(f"  {k}: {v:,}" if isinstance(v, int) else f"  {k}: {v}")

    clean_df.to_parquet(PROCESSED_PARQUET, index=False)
    print(f"\nGuardado dataset limpio en: {PROCESSED_PARQUET}")
    print(f"Filas finales: {len(clean_df):,}")

    stats_path = os.path.join(SUMMARY_DIR, "cleaning_stats.csv")
    pd.Series(stats).to_csv(stats_path, header=["value"])
    print(f"Estadisticas de limpieza guardadas en: {stats_path}")


if __name__ == "__main__":
    main()
