PRAGMA foreign_keys = ON;
CREATE TABLE projects (
    project_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    district TEXT NOT NULL
);
CREATE TABLE listings (
    listing_id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(project_id),
    district TEXT NOT NULL,
    price_vnd INTEGER NOT NULL CHECK(price_vnd BETWEEN 100000000 AND 100000000000),
    area_m2 REAL NOT NULL CHECK(area_m2 BETWEEN 10 AND 1000),
    bedrooms INTEGER NOT NULL CHECK(bedrooms BETWEEN 1 AND 10),
    listed_date TEXT NOT NULL,
    source TEXT NOT NULL
);
CREATE INDEX ix_listings_district_price ON listings(district,price_vnd);
CREATE INDEX ix_listings_date ON listings(listed_date);
CREATE VIEW listing_metrics AS
SELECT l.*,p.name AS project_name, 1.0 * l.price_vnd/l.area_m2 AS price_per_m2_vnd
FROM listings l JOIN projects p USING(project_id);
