import pandas as pd

PAYMENT_TYPE_MAP = {
    1: "Credit card",
    2: "Cash",
    3: "No charge",
    4: "Dispute",
    5: "Unknown",
    6: "Voided trip",
}

RATE_CODE_MAP = {
    1: "Standard rate",
    2: "JFK",
    3: "Newark",
    4: "Nassau or Westchester",
    5: "Negotiated fare",
    6: "Group ride",
}


def _datetime_id(dt: pd.Series) -> pd.Series:
    """Encode datetime as integer key: YYYYMMDDHHmm."""
    return (
        dt.dt.year * 100_000_000
        + dt.dt.month * 1_000_000
        + dt.dt.day * 10_000
        + dt.dt.hour * 100
        + dt.dt.minute
    )


def build_dim_datetime(df: pd.DataFrame) -> pd.DataFrame:
    pickups = df["tpep_pickup_datetime"]
    dropoffs = df["tpep_dropoff_datetime"]
    all_dts = pd.concat([pickups, dropoffs]).drop_duplicates().sort_values()

    dim = pd.DataFrame({"full_datetime": all_dts})
    dim["datetime_id"] = _datetime_id(dim["full_datetime"])
    dim["year"]        = dim["full_datetime"].dt.year
    dim["month"]       = dim["full_datetime"].dt.month
    dim["day"]         = dim["full_datetime"].dt.day
    dim["hour"]        = dim["full_datetime"].dt.hour
    dim["day_of_week"] = dim["full_datetime"].dt.dayofweek
    dim["is_weekend"]  = dim["day_of_week"] >= 5
    return dim.drop_duplicates("datetime_id").reset_index(drop=True)


def build_dim_payment_type() -> pd.DataFrame:
    return pd.DataFrame([
        {"payment_type_id": k, "description": v}
        for k, v in PAYMENT_TYPE_MAP.items()
    ])


def build_dim_rate_code() -> pd.DataFrame:
    return pd.DataFrame([
        {"rate_code_id": k, "description": v}
        for k, v in RATE_CODE_MAP.items()
    ])


def build_dim_location() -> pd.DataFrame:
    """
    Load the TLC taxi zone lookup CSV (bundled with this repo).
    Falls back to a stub if the file is missing.
    """
    try:
        zones = pd.read_csv("data/taxi_zone_lookup.csv")
        zones.columns = ["location_id", "borough", "zone", "service_zone"]
        return zones
    except FileNotFoundError:
        print("[transform] taxi_zone_lookup.csv not found — using stub dim_location")
        return pd.DataFrame({
            "location_id": range(1, 266),
            "borough": ["Unknown"] * 265,
            "zone": [f"Zone {i}" for i in range(1, 266)],
            "service_zone": ["Unknown"] * 265,
        })


def build_fact_trips(df: pd.DataFrame) -> pd.DataFrame:
    fact = pd.DataFrame({
        "vendor_id":             df["VendorID"].astype("Int16"),
        "pickup_datetime_id":    _datetime_id(df["tpep_pickup_datetime"]),
        "dropoff_datetime_id":   _datetime_id(df["tpep_dropoff_datetime"]),
        "passenger_count":       df["passenger_count"].astype("Int16"),
        "trip_distance":         df["trip_distance"].round(2),
        "pickup_location_id":    df["PULocationID"].astype("Int16"),
        "dropoff_location_id":   df["DOLocationID"].astype("Int16"),
        "rate_code_id":          df["RatecodeID"].astype("Int16"),
        "payment_type_id":       df["payment_type"].astype("Int16"),
        "fare_amount":           df["fare_amount"].round(2),
        "extra":                 df.get("extra", 0.0).round(2),
        "mta_tax":               df.get("mta_tax", 0.0).round(2),
        "tip_amount":            df.get("tip_amount", 0.0).round(2),
        "tolls_amount":          df.get("tolls_amount", 0.0).round(2),
        "improvement_surcharge": df.get("improvement_surcharge", 0.0).round(2),
        "congestion_surcharge":  df.get("congestion_surcharge", 0.0).round(2),
        "total_amount":          df["total_amount"].round(2),
    })
    return fact.reset_index(drop=True)


def run(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    print(f"[transform] Building star schema from {len(df):,} validated rows...")
    tables = {
        "dim_datetime":     build_dim_datetime(df),
        "dim_location":     build_dim_location(),
        "dim_payment_type": build_dim_payment_type(),
        "dim_rate_code":    build_dim_rate_code(),
        "fact_trips":       build_fact_trips(df),
    }
    for name, tbl in tables.items():
        print(f"[transform]   {name}: {len(tbl):,} rows")
    return tables
