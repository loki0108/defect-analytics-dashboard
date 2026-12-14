-- Bugs opened vs bugs closed each month (2019-01 to 2025-12).
-- "Resolved" counts every closure (any resolution), since it measures backlog flow.
WITH incoming AS (
    SELECT created_month AS month, COUNT(*) AS incoming
    FROM bugs
    GROUP BY created_month
),
resolved AS (
    SELECT resolved_month AS month, COUNT(*) AS resolved
    FROM bugs
    WHERE resolved_month IS NOT NULL
    GROUP BY resolved_month
)
SELECT
    i.month,
    i.incoming,
    COALESCE(r.resolved, 0) AS resolved
FROM incoming i
LEFT JOIN resolved r ON r.month = i.month
ORDER BY i.month;