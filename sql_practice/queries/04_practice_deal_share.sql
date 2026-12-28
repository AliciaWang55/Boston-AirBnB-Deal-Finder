-- Practice deal: price under $100 and rating at least 4.82
SELECT n.name AS neighborhood,
       COUNT(*) AS listings,
       ROUND(100.0 * AVG(CASE WHEN l.price < 100 AND l.rating >= 4.82
                             THEN 1.0 ELSE 0.0 END), 2) AS deal_percent
FROM listings AS l
JOIN neighborhoods AS n ON l.neighborhood_id = n.neighborhood_id
WHERE l.number_of_reviews > 1 AND l.rating IS NOT NULL
GROUP BY n.name
ORDER BY deal_percent DESC;
