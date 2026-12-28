-- Optional. Run after importing the original notebook's exported map CSV.
-- These are the notebook's model-based labels for the exported rows.
SELECT n.name AS neighborhood,
       COUNT(*) AS exported_listings,
       SUM(s.good_deal) AS good_deals,
       ROUND(100.0 * SUM(s.good_deal) / COUNT(*), 2) AS good_deal_percent
FROM scored_listings AS s
JOIN neighborhoods AS n ON s.neighborhood_id = n.neighborhood_id
GROUP BY n.neighborhood_id, n.name
ORDER BY good_deal_percent DESC, n.name ASC;
