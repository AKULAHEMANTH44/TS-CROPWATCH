-- Fast‑track Stage A: PostGIS schema for TS‑CropWatch cadastral parcels
-- Run this script on a PostGIS‑enabled PostgreSQL database (e.g., via psql).

CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS parcels (
    id                BIGSERIAL PRIMARY KEY,
    objectid_12        BIGINT     NOT NULL,
    parcel_num         TEXT       NOT NULL,
    subdivision_text   TEXT,
    new_district       TEXT       NOT NULL,
    new_mandal         TEXT       NOT NULL,
    new_villagename    TEXT       NOT NULL,
    classification_code TEXT,
    shape              geometry(MultiPolygon, 4326) NOT NULL,
    shape_length       DOUBLE PRECISION,
    shape_area         DOUBLE PRECISION,
    provenance_hash    TEXT       NOT NULL,
    provenance_source  TEXT       NOT NULL,
    provenance_date    TIMESTAMP WITH TIME ZONE NOT NULL,
    imported_at        TIMESTAMP WITH TIME ZONE,
    is_valid           BOOLEAN    DEFAULT FALSE,
    validation_errors  TEXT
);

-- Indexes for fast lookup and matching
CREATE INDEX IF NOT EXISTS idx_parcels_composite_key ON parcels (new_district, new_mandal, new_villagename, parcel_num);
CREATE INDEX IF NOT EXISTS idx_parcels_geom ON parcels USING GIST (shape);

-- Table to record provenance entries (optional separate log)
CREATE TABLE IF NOT EXISTS provenance_log (
    id                BIGSERIAL PRIMARY KEY,
    source_url        TEXT NOT NULL,
    retrieval_date    TIMESTAMP WITH TIME ZONE NOT NULL,
    file_hash_sha256  TEXT NOT NULL,
    crs               TEXT NOT NULL,
    notes             TEXT,
    created_at        TIMESTAMP WITH TIME ZONE DEFAULT now()
);
