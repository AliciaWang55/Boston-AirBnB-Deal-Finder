-- Which reviewed listings cost less than $100 and have a rating of 4.8 or more?
SELECT listing_id, room_type, price, rating
FROM listings
WHERE price < 100
  AND rating >= 4.8
  AND number_of_reviews > 1
ORDER BY price ASC, listing_id ASC
LIMIT 10;
