-- How many reviewed listings are in each neighborhood, and what is their average price?
SELECT n.name AS neighborhood,
       COUNT(*) AS listing_count,
       ROUND(AVG(l.price), 2) AS average_price
FROM listings AS l
JOIN neighborhoods AS n ON l.neighborhood_id = n.neighborhood_id
WHERE l.number_of_reviews > 1
GROUP BY n.neighborhood_id, n.name
ORDER BY average_price DESC, n.name ASC;
