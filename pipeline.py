import time
import extract
import validate
import transform
import load
from config import TLC_YEAR, TLC_MONTH


def run(year: int = TLC_YEAR, month: int = TLC_MONTH) -> None:
    start = time.time()
    print(f"\n{'='*55}")
    print(f"  ETL Pipeline — NYC Taxi {year}-{month:02d}")
    print(f"{'='*55}\n")

    # Extract
    print("--- EXTRACT ---")
    raw_df = extract.run(year, month)

    # Validate
    print("\n--- VALIDATE ---")
    clean_df, validation_results = validate.run(raw_df)

    failed = [r for r in validation_results if not r["passed"]]
    if len(failed) > 6:
        print(f"[pipeline] WARNING: {len(failed)} validation steps failed — review before loading")

    # Transform
    print("\n--- TRANSFORM ---")
    tables = transform.run(clean_df)

    # Load
    print("\n--- LOAD ---")
    load.run(tables)

    elapsed = time.time() - start
    print(f"\n{'='*55}")
    print(f"  Pipeline complete in {elapsed:.1f}s")
    print(f"  Fact rows loaded: {len(tables['fact_trips']):,}")
    print(f"{'='*55}\n")


if __name__ == "__main__":
    run()
