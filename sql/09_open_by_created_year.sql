-- How many bugs from each year are still open: shows how old the backlog is.
SELECT
    SUBSTR(created_month, 1, 4)                  AS created_year,
    COUNT(*)                                     AS total_bugs,
    SUM(is_open)                                 AS still_open,
    ROUND(100.0 * SUM(is_open) / COUNT(*), 1)    AS open_pct
FROM bugs
GROUP BY SUBSTR(created_month, 1, 4)
ORDER BY created_year;