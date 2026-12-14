-- Share of bugs that were reopened after being resolved.
-- Denominator: bugs resolved at least once (currently resolved, or reopened before).
SELECT
    COUNT(*)                                          AS ever_resolved_bugs,
    SUM(was_reopened)                                 AS reopened_bugs,
    ROUND(100.0 * SUM(was_reopened) / COUNT(*), 1)    AS reopen_rate_pct
FROM bugs
WHERE resolved IS NOT NULL
   OR reopen_count > 0;