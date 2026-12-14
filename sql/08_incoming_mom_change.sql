-- Month-over-month change in incoming bugs, using the LAG() window function.
-- NULLIF avoids division by zero if a month had no incoming bugs.
WITH monthly AS (
    SELECT created_month AS month, COUNT(*) AS incoming
    FROM bugs
    GROUP BY created_month
)
SELECT
    month,
    incoming,
    LAG(incoming) OVER (ORDER BY month)              AS prev_month,
    incoming - LAG(incoming) OVER (ORDER BY month)   AS change,
    ROUND(100.0 * (incoming - LAG(incoming) OVER (ORDER BY month))
          / NULLIF(LAG(incoming) OVER (ORDER BY month), 0), 1) AS pct_change
FROM monthly
ORDER BY month;