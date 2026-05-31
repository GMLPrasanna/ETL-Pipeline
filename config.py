import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "taxi_db"),
    "user": os.getenv("DB_USER", os.popen("whoami").read().strip()),
    "password": os.getenv("DB_PASSWORD", ""),
}

DB_URL = (
    f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

# NYC TLC yellow taxi data — one parquet file per month (~200K–3M rows)
TLC_BASE_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data"
TLC_YEAR = 2024
TLC_MONTH = 1  # January 2024

# AWS S3 (stubbed — set env vars to enable real upload)
S3_BUCKET = os.getenv("S3_BUCKET", "")
S3_PREFIX = "raw/nyc-taxi/"
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
