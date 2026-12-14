-- MTTR per priority level, ordered by severity.
SELECT
    priority,
    COUNT(*)                        AS fixed_bugs,
    ROUND(AVG(resolution_days), 1)  AS mttr_days
FROM bugs
WHERE resolution = 'Fixed'
GROUP BY priority
ORDER BY CASE priority
    WHEN 'Blocker'  THEN 1
    WHEN 'Critical' THEN 2
    WHEN 'Major'    THEN 3
    WHEN 'Minor'    THEN 4
    ELSE 5
END;