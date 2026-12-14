-- MTTR (mean time to resolve) across all fixed bugs.
-- Only resolution = 'Fixed': duplicates/won't-fix are closures, not repairs.
SELECT
    COUNT(*)                        AS fixed_bugs,
    ROUND(AVG(resolution_days), 1)  AS mttr_days
FROM bugs
WHERE resolution = 'Fixed';