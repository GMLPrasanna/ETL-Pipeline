import os
import requests
import pandas as pd
from tqdm import tqdm
from config import TLC_BASE_URL, TLC_YEAR, TLC_MONTH, S3_BUCKET, S3_PREFIX

RAW_DIR = "data/raw"


def download_tlc_data(year: int = TLC_YEAR, month: int = TLC_MONTH) -> str:
    """Download NYC TLC yellow taxi parquet from the REST API endpoint."""
    os.makedirs(RAW_DIR, exist_ok=True)
    filename = f"yellow_tripdata_{year}-{month:02d}.parquet"
    local_path = os.path.join(RAW_DIR, filename)

    if os.path.exists(local_path):
        print(f"[extract] File already cached: {local_path}")
        return local_path

    url = f"{TLC_BASE_URL}/{filename}"
    print(f"[extract] Downloading from TLC API: {url}")

    response = requests.get(url, stream=True, timeout=120)
    response.raise_for_status()

    total = int(response.headers.get("content-length", 0))
    with open(local_path, "wb") as f, tqdm(total=total, unit="B", unit_scale=True) as bar:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
            bar.update(len(chunk))

    print(f"[extract] Saved to {local_path}")
    return local_path


def upload_to_s3(local_path: str) -> None:
    """Upload raw file to S3. Skipped if S3_BUCKET is not configured."""
    if not S3_BUCKET:
        print("[extract] S3_BUCKET not set — skipping S3 upload (stub)")
        return

    import boto3
    s3 = boto3.client("s3")
    key = S3_PREFIX + os.path.basename(local_path)
    print(f"[extract] Uploading to s3://{S3_BUCKET}/{key}")
    s3.upload_file(local_path, S3_BUCKET, key)
    print("[extract] S3 upload complete")


def load_raw(local_path: str) -> pd.DataFrame:
    """Read the parquet file into a DataFrame."""
    print(f"[extract] Loading parquet: {local_path}")
    df = pd.read_parquet(local_path)
    print(f"[extract] Loaded {len(df):,} rows, {len(df.columns)} columns")
    return df


def run(year: int = TLC_YEAR, month: int = TLC_MONTH) -> pd.DataFrame:
    path = download_tlc_data(year, month)
    upload_to_s3(path)
    return load_raw(path)


if __name__ == "__main__":
    df = run()
    print(df.head())
