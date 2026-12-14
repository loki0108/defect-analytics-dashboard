-- Top 10 components by bug count, with their critical (Blocker + Critical) bugs.
-- A bug tagged with two components counts in both, so shares can add up past 100%.
SELECT
    bc.component,
    COUNT(*)                                              AS total_bugs,
    SUM(b.is_critical)                                    AS critical_bugs,
    ROUND(100.0 * SUM(b.is_critical) / COUNT(*), 1)       AS pct_critical_in_component,
    ROUND(100.0 * SUM(b.is_critical)
          / (SELECT SUM(is_critical) FROM bugs), 1)       AS share_of_all_critical_pct
FROM bug_components bc
JOIN bugs b ON b.key = bc.key
WHERE bc.component <> 'unassigned'
GROUP BY bc.component
ORDER BY total_bugs DESC
LIMIT 10;