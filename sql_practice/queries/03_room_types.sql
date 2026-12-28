-- How do average prices differ by room type among reviewed listings?
SELECT room_type,
       COUNT(*) AS listing_count,
       ROUND(AVG(price), 2) AS average_price
FROM listings
WHERE number_of_reviews > 1
  AND room_type IS NOT NULL
GROUP BY room_type
ORDER BY average_price DESC, room_type ASC;
