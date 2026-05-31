import pandas as pd

REQUIRED_COLUMNS = [
    "tpep_pickup_datetime", "tpep_dropoff_datetime",
    "passenger_count", "trip_distance",
    "PULocationID", "DOLocationID",
    "RatecodeID", "payment_type",
    "fare_amount", "total_amount",
]

VALID_LOCATION_IDS = set(range(1, 266))   # TLC zones 1–265
VALID_PAYMENT_TYPES = {1, 2, 3, 4, 5, 6}
VALID_RATE_CODES = {1, 2, 3, 4, 5, 6}


def _check(name: str, passed: bool, detail: str = "") -> dict:
    status = "PASS" if passed else "FAIL"
    msg = f"[validate] Step {name}: {status}"
    if detail:
        msg += f" — {detail}"
    print(msg)
    return {"step": name, "passed": passed, "detail": detail}


def run(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """
    12-step validation framework.
    Returns (cleaned_df, results) where results is a list of step outcomes.
    """
    results = []
    original_count = len(df)

    # Step 1 — Schema: all required columns present
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    results.append(_check("01_schema", not missing, f"missing: {missing}" if missing else "all columns present"))

    # Step 2 — Data types: datetime columns parseable
    try:
        df["tpep_pickup_datetime"] = pd.to_datetime(df["tpep_pickup_datetime"])
        df["tpep_dropoff_datetime"] = pd.to_datetime(df["tpep_dropoff_datetime"])
        results.append(_check("02_dtypes", True, "datetime columns parsed"))
    except Exception as e:
        results.append(_check("02_dtypes", False, str(e)))

    # Step 3 — Nulls: drop rows missing critical fields
    before = len(df)
    df = df.dropna(subset=["tpep_pickup_datetime", "tpep_dropoff_datetime", "total_amount", "fare_amount"])
    dropped = before - len(df)
    results.append(_check("03_nulls", dropped == 0, f"dropped {dropped:,} rows with null critical fields"))

    # Step 4 — Negative values: fare and total must be >= 0
    neg_mask = (df["fare_amount"] < 0) | (df["total_amount"] < 0) | (df["trip_distance"] < 0)
    neg_count = neg_mask.sum()
    df = df[~neg_mask]
    results.append(_check("04_negative_values", neg_count == 0, f"removed {neg_count:,} rows with negative amounts"))

    # Step 5 — Zero passengers: passenger_count must be >= 1
    zero_pax = (df["passenger_count"].fillna(0) < 1).sum()
    df = df[df["passenger_count"].fillna(0) >= 1]
    results.append(_check("05_zero_passengers", zero_pax == 0, f"removed {zero_pax:,} rows with zero/null passengers"))

    # Step 6 — Date logic: pickup must be before dropoff
    invalid_dates = (df["tpep_pickup_datetime"] >= df["tpep_dropoff_datetime"]).sum()
    df = df[df["tpep_pickup_datetime"] < df["tpep_dropoff_datetime"]]
    results.append(_check("06_date_logic", invalid_dates == 0, f"removed {invalid_dates:,} rows where pickup >= dropoff"))

    # Step 7 — Duplicates
    dupes = df.duplicated().sum()
    df = df.drop_duplicates()
    results.append(_check("07_duplicates", dupes == 0, f"removed {dupes:,} duplicate rows"))

    # Step 8 — Location IDs valid
    invalid_locs = (~df["PULocationID"].isin(VALID_LOCATION_IDS) | ~df["DOLocationID"].isin(VALID_LOCATION_IDS)).sum()
    df = df[df["PULocationID"].isin(VALID_LOCATION_IDS) & df["DOLocationID"].isin(VALID_LOCATION_IDS)]
    results.append(_check("08_location_ids", invalid_locs == 0, f"removed {invalid_locs:,} rows with invalid location IDs"))

    # Step 9 — Payment type valid
    invalid_pay = (~df["payment_type"].isin(VALID_PAYMENT_TYPES)).sum()
    df = df[df["payment_type"].isin(VALID_PAYMENT_TYPES)]
    results.append(_check("09_payment_type", invalid_pay == 0, f"removed {invalid_pay:,} rows with invalid payment types"))

    # Step 10 — Rate code valid
    invalid_rate = (~df["RatecodeID"].isin(VALID_RATE_CODES)).sum()
    df = df[df["RatecodeID"].isin(VALID_RATE_CODES)]
    results.append(_check("10_rate_code", invalid_rate == 0, f"removed {invalid_rate:,} rows with invalid rate codes"))

    # Step 11 — Outliers: trip_distance > 200 miles or fare > $1,000
    outliers = ((df["trip_distance"] > 200) | (df["fare_amount"] > 1000)).sum()
    df = df[(df["trip_distance"] <= 200) & (df["fare_amount"] <= 1000)]
    results.append(_check("11_outliers", outliers == 0, f"removed {outliers:,} extreme outlier rows"))

    # Step 12 — Completeness: >= 95% non-null across key fields
    completeness = df[REQUIRED_COLUMNS].notna().mean().mean()
    results.append(_check("12_completeness", completeness >= 0.95, f"{completeness:.1%} completeness across key fields"))

    passed = sum(1 for r in results if r["passed"])
    final_count = len(df)
    integrity_pct = final_count / original_count * 100
    print(f"\n[validate] {passed}/12 checks passed | {final_count:,}/{original_count:,} rows retained ({integrity_pct:.1f}% data integrity)")

    return df, results
