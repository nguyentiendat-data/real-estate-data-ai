-- Counts and median price per m² by district (even/odd groups supported).
WITH ranked AS (
    SELECT district, price_per_m2_vnd,
      ROW_NUMBER() OVER (PARTITION BY district ORDER BY price_per_m2_vnd) AS rn,
      COUNT(*) OVER (PARTITION BY district) AS n
    FROM listing_metrics
)
SELECT district, max(n) AS listing_count, avg(price_per_m2_vnd) AS median_ppm_vnd
FROM ranked WHERE rn IN ((n+1)/2,(n+2)/2) GROUP BY district ORDER BY district;

-- Monthly listing count and average asking price; not transaction prices.
SELECT substr(listed_date,1,7) AS month, COUNT(*) AS listings,
       ROUND(AVG(price_vnd),0) AS avg_asking_price_vnd
FROM listings GROUP BY month ORDER BY month;

-- Use parameters in Python for interactive price / district filters.
SELECT listing_id, project_name, district, price_vnd, area_m2
FROM listing_metrics WHERE price_vnd < 3000000000
ORDER BY price_vnd, listing_id LIMIT 5;
