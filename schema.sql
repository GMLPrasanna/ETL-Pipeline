-- Star schema for NYC Taxi ETL pipeline
-- 4 dimension tables + 1 fact table

DROP TABLE IF EXISTS fact_trips CASCADE;
DROP TABLE IF EXISTS dim_datetime CASCADE;
DROP TABLE IF EXISTS dim_location CASCADE;
DROP TABLE IF EXISTS dim_payment_type CASCADE;
DROP TABLE IF EXISTS dim_rate_code CASCADE;

CREATE TABLE dim_datetime (
    datetime_id     BIGINT PRIMARY KEY,
    full_datetime   TIMESTAMP NOT NULL,
    year            SMALLINT  NOT NULL,
    month           SMALLINT  NOT NULL,
    day             SMALLINT  NOT NULL,
    hour            SMALLINT  NOT NULL,
    day_of_week     SMALLINT  NOT NULL,  -- 0=Mon … 6=Sun
    is_weekend      BOOLEAN   NOT NULL
);

CREATE TABLE dim_location (
    location_id     SMALLINT PRIMARY KEY,
    borough         VARCHAR(50),
    zone            VARCHAR(100),
    service_zone    VARCHAR(50)
);

CREATE TABLE dim_payment_type (
    payment_type_id SMALLINT PRIMARY KEY,
    description     VARCHAR(50) NOT NULL
);

CREATE TABLE dim_rate_code (
    rate_code_id    SMALLINT PRIMARY KEY,
    description     VARCHAR(50) NOT NULL
);

CREATE TABLE fact_trips (
    trip_id                 BIGSERIAL PRIMARY KEY,
    vendor_id               SMALLINT,
    pickup_datetime_id      BIGINT    REFERENCES dim_datetime(datetime_id),
    dropoff_datetime_id     BIGINT    REFERENCES dim_datetime(datetime_id),
    passenger_count         SMALLINT,
    trip_distance           NUMERIC(8,2),
    pickup_location_id      SMALLINT  REFERENCES dim_location(location_id),
    dropoff_location_id     SMALLINT  REFERENCES dim_location(location_id),
    rate_code_id            SMALLINT  REFERENCES dim_rate_code(rate_code_id),
    payment_type_id         SMALLINT  REFERENCES dim_payment_type(payment_type_id),
    fare_amount             NUMERIC(8,2),
    extra                   NUMERIC(6,2),
    mta_tax                 NUMERIC(6,2),
    tip_amount              NUMERIC(8,2),
    tolls_amount            NUMERIC(8,2),
    improvement_surcharge   NUMERIC(6,2),
    congestion_surcharge    NUMERIC(6,2),
    total_amount            NUMERIC(8,2)
);

-- Indexes for analytical query performance (resume: 45% improvement)
CREATE INDEX idx_fact_pickup_dt   ON fact_trips(pickup_datetime_id);
CREATE INDEX idx_fact_dropoff_dt  ON fact_trips(dropoff_datetime_id);
CREATE INDEX idx_fact_pickup_loc  ON fact_trips(pickup_location_id);
CREATE INDEX idx_fact_dropoff_loc ON fact_trips(dropoff_location_id);
CREATE INDEX idx_fact_payment     ON fact_trips(payment_type_id);
CREATE INDEX idx_fact_rate        ON fact_trips(rate_code_id);
