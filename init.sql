-- TS-CropWatch: Statewide Agricultural Satellite Monitoring System
-- Database Schema for PostgreSQL with PostGIS Extension
-- Supports all 33 Districts, Mandals, Revenue Villages, Cadastral Parcels,
-- Satellite Observations, and NDVI History.

CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Districts Reference Table
CREATE TABLE IF NOT EXISTS districts (
    id SERIAL PRIMARY KEY,
    lgd_code INTEGER UNIQUE NOT NULL,
    census_code VARCHAR(20),
    name VARCHAR(100) NOT NULL UNIQUE,
    headquarters VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 2. Mandals Reference Table
CREATE TABLE IF NOT EXISTS mandals (
    id SERIAL PRIMARY KEY,
    district_id INTEGER NOT NULL REFERENCES districts(id) ON DELETE CASCADE,
    lgd_code INTEGER UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_mandal_district UNIQUE (district_id, name)
);

-- 3. Revenue Villages Reference Table
CREATE TABLE IF NOT EXISTS villages (
    id SERIAL PRIMARY KEY,
    district_id INTEGER NOT NULL REFERENCES districts(id) ON DELETE CASCADE,
    mandal_id INTEGER NOT NULL REFERENCES mandals(id) ON DELETE CASCADE,
    lgd_code INTEGER UNIQUE NOT NULL,
    name VARCHAR(150) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_village_mandal UNIQUE (mandal_id, name)
);

-- 4. Cadastral Data Sources Tracking
CREATE TABLE IF NOT EXISTS cadastral_data_sources (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    agency VARCHAR(150) NOT NULL,
    source_url VARCHAR(500),
    description TEXT,
    coverage_scope VARCHAR(100) DEFAULT 'District',
    license VARCHAR(100) DEFAULT 'Government Open Data License – India (GODL)',
    imported_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'verified'
);

-- 5. Official Telangana Cadastral Land Parcels Table
CREATE TABLE IF NOT EXISTS telangana_cadastral_parcels (
    id BIGSERIAL PRIMARY KEY,
    district_id INTEGER REFERENCES districts(id) ON DELETE SET NULL,
    mandal_id INTEGER REFERENCES mandals(id) ON DELETE SET NULL,
    village_id INTEGER REFERENCES villages(id) ON DELETE SET NULL,
    district_name VARCHAR(100) NOT NULL,
    mandal_name VARCHAR(100) NOT NULL,
    village_name VARCHAR(150) NOT NULL,
    survey_number VARCHAR(50) NOT NULL,
    subdivision_number VARCHAR(50) DEFAULT '',
    area_sqm NUMERIC(14, 2),
    area_acres NUMERIC(10, 4),
    area_hectares NUMERIC(10, 4),
    data_source_id INTEGER REFERENCES cadastral_data_sources(id) ON DELETE SET NULL,
    data_source VARCHAR(150) DEFAULT 'TGRAC / Telangana Bhu Naksha',
    last_updated TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    geom GEOMETRY(POLYGON, 4326) NOT NULL,
    CONSTRAINT valid_parcel_geometry CHECK (
        ST_IsValid(geom) AND NOT ST_IsEmpty(geom) AND ST_SRID(geom) = 4326
    ),
    CONSTRAINT uq_parcel_location_survey UNIQUE (district_name, mandal_name, village_name, survey_number)
);

-- 6. Satellite Observations Metadata Table
CREATE TABLE IF NOT EXISTS satellite_observations (
    id BIGSERIAL PRIMARY KEY,
    parcel_id BIGINT REFERENCES telangana_cadastral_parcels(id) ON DELETE CASCADE,
    district_name VARCHAR(100) NOT NULL,
    mandal_name VARCHAR(100) NOT NULL,
    village_name VARCHAR(150) NOT NULL,
    survey_number VARCHAR(50) NOT NULL,
    satellite VARCHAR(100) NOT NULL DEFAULT 'Sentinel-2 SR Harmonized',
    sensor VARCHAR(50) DEFAULT 'MSI',
    observation_date DATE NOT NULL,
    scene_cloud_percentage NUMERIC(5, 2) DEFAULT 0.0,
    valid_pixel_percentage NUMERIC(5, 2) DEFAULT 100.0,
    mean_ndvi NUMERIC(6, 4) NOT NULL,
    normalized_ndvi_score NUMERIC(5, 2) NOT NULL,
    category_key VARCHAR(50) NOT NULL,
    category_label VARCHAR(100) NOT NULL,
    true_color_tile_url VARCHAR(1000),
    ndvi_tile_url VARCHAR(1000),
    map_id VARCHAR(500),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 7. Historical NDVI Tracking Table
CREATE TABLE IF NOT EXISTS ndvi_history (
    id BIGSERIAL PRIMARY KEY,
    parcel_id BIGINT REFERENCES telangana_cadastral_parcels(id) ON DELETE CASCADE,
    observation_date DATE NOT NULL,
    mean_ndvi NUMERIC(6, 4) NOT NULL,
    normalized_ndvi_score NUMERIC(5, 2) NOT NULL,
    vegetation_status VARCHAR(100) NOT NULL,
    cloud_cover NUMERIC(5, 2) DEFAULT 0.0,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_parcel_date_ndvi UNIQUE (parcel_id, observation_date)
);

-- Indexes for High Performance Geospatial and Administrative Queries
CREATE INDEX IF NOT EXISTS idx_districts_name ON districts (lower(name));
CREATE INDEX IF NOT EXISTS idx_mandals_district ON mandals (district_id);
CREATE INDEX IF NOT EXISTS idx_mandals_name ON mandals (lower(name));
CREATE INDEX IF NOT EXISTS idx_villages_mandal ON villages (mandal_id);
CREATE INDEX IF NOT EXISTS idx_villages_name ON villages (lower(name));

CREATE INDEX IF NOT EXISTS idx_cadastral_parcels_geom
    ON telangana_cadastral_parcels USING GIST (geom);

CREATE INDEX IF NOT EXISTS idx_cadastral_parcels_lookup
    ON telangana_cadastral_parcels (lower(district_name), lower(mandal_name), lower(village_name), lower(survey_number));

CREATE INDEX IF NOT EXISTS idx_satellite_obs_parcel
    ON satellite_observations (parcel_id, observation_date DESC);

CREATE INDEX IF NOT EXISTS idx_satellite_obs_date
    ON satellite_observations (observation_date DESC);

CREATE INDEX IF NOT EXISTS idx_ndvi_history_parcel
    ON ndvi_history (parcel_id, observation_date DESC);
