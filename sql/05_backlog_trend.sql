-- Open backlog at the end of each month = running total of (incoming - resolved).
-- Window function: SUM() OVER an ordered, growing frame.
-- Note: covers bugs created since 2019 only.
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
),
monthly AS (
    SELECT i.month, i.incoming, COALESCE(r.resolved, 0) AS resolved
    FROM incoming i
    LEFT JOIN resolved r ON r.month = i.month
)
SELECT
    month,
    incoming,
    resolved,
    SUM(incoming - resolved) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS open_backlog
FROM monthly
ORDER BY month;