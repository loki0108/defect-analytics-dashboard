-- MTTR per component. Components with fewer than 20 fixed bugs are excluded
-- because averages over tiny samples are unreliable.
SELECT
    bc.component,
    COUNT(*)                          AS fixed_bugs,
    ROUND(AVG(b.resolution_days), 1)  AS mttr_days
FROM bugs b
JOIN bug_components bc ON bc.key = b.key
WHERE b.resolution = 'Fixed'
  AND bc.component <> 'unassigned'
GROUP BY bc.component
HAVING COUNT(*) >= 20
ORDER BY mttr_days DESC;