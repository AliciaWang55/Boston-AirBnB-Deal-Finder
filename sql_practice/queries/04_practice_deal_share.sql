-- Practice definition only. A listing costs less than 80% of the average
-- for its neighborhood and room type and has a rating of at least 4.82.
-- The benchmark uses reviewed listings. Only groups with 5+ listings qualify.
WITH benchmarks AS (
    SELECT neighborhood_id, room_type, AVG(price) AS average_price
    FROM listings
    WHERE number_of_reviews > 1
      AND neighborhood_id IS NOT NULL
      AND room_type IS NOT NULL
    GROUP BY neighborhood_id, room_type
    HAVING COUNT(*) >= 5
)
SELECT n.name AS neighborhood,
       COUNT(*) AS eligible_rated_listings,
       SUM(CASE WHEN l.price < 0.8 * b.average_price AND l.rating >= 4.82
                THEN 1 ELSE 0 END) AS practice_deals,
       ROUND(100.0 * SUM(CASE WHEN l.price < 0.8 * b.average_price AND l.rating >= 4.82
                              THEN 1 ELSE 0 END) / COUNT(*), 2) AS practice_deal_percent
FROM listings AS l
JOIN benchmarks AS b
  ON l.neighborhood_id = b.neighborhood_id AND l.room_type = b.room_type
JOIN neighborhoods AS n ON l.neighborhood_id = n.neighborhood_id
WHERE l.number_of_reviews > 1
  AND l.rating IS NOT NULL
GROUP BY n.neighborhood_id, n.name
ORDER BY practice_deal_percent DESC, n.name ASC;
