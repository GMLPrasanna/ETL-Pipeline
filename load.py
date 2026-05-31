import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_URL

# Dimension tables must be loaded before fact_trips (FK constraints)
LOAD_ORDER = ["dim_datetime", "dim_location", "dim_payment_type", "dim_rate_code", "fact_trips"]


def get_engine():
    return create_engine(DB_URL)


def init_schema(engine) -> None:
    print("[load] Initialising star schema...")
    with open("schema.sql") as f:
        ddl = f.read()
    with engine.begin() as conn:
        conn.execute(text(ddl))
    print("[load] Schema ready")


def load_table(engine, name: str, df: pd.DataFrame, chunksize: int = 10_000) -> None:
    print(f"[load] Loading {name}: {len(df):,} rows...")
    df.to_sql(
        name,
        engine,
        if_exists="append",
        index=False,
        chunksize=chunksize,
        method="multi",
    )
    print(f"[load] {name} done")


def run(tables: dict[str, pd.DataFrame]) -> None:
    engine = get_engine()
    init_schema(engine)
    for table_name in LOAD_ORDER:
        if table_name in tables:
            load_table(engine, table_name, tables[table_name])
    print("[load] All tables loaded successfully")
