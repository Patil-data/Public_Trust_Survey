-- name: press_by_year
-- Weighted share of people with "hardly any" confidence in the press, per survey year.
SELECT r.year,
       ROUND(100.0 * SUM(CASE WHEN c.answer = 3 THEN r.weight ELSE 0 END) / SUM(r.weight), 1) AS pct_hardly_any,
       COUNT(*) AS n
FROM confidence c
JOIN respondents r ON r.respondent_id = c.respondent_id
WHERE c.institution = 'Press'
GROUP BY r.year
ORDER BY r.year;

-- name: press_by_party
SELECT r.year, r.party,
       ROUND(100.0 * SUM(CASE WHEN c.answer = 3 THEN r.weight ELSE 0 END) / SUM(r.weight), 1) AS pct_hardly_any,
       COUNT(*) AS n
FROM confidence c
JOIN respondents r ON r.respondent_id = c.respondent_id
WHERE c.institution = 'Press' AND r.party IN ('Democrat', 'Independent', 'Republican')
GROUP BY r.year, r.party
ORDER BY r.year, r.party;

-- name: institutions_change
-- CTE + window function: rank institutions by how much distrust rose from 2000 to 2024.
WITH yearly AS (
    SELECT c.institution, r.year,
           100.0 * SUM(CASE WHEN c.answer = 3 THEN r.weight ELSE 0 END) / SUM(r.weight) AS pct
    FROM confidence c
    JOIN respondents r ON r.respondent_id = c.respondent_id
    WHERE r.year IN (2000, 2024)
    GROUP BY c.institution, r.year
),
wide AS (
    SELECT institution,
           MAX(CASE WHEN year = 2000 THEN pct END) AS pct_2000,
           MAX(CASE WHEN year = 2024 THEN pct END) AS pct_2024
    FROM yearly
    GROUP BY institution
)
SELECT institution,
       ROUND(pct_2000, 1) AS pct_2000,
       ROUND(pct_2024, 1) AS pct_2024,
       ROUND(pct_2024 - pct_2000, 1) AS change_points,
       RANK() OVER (ORDER BY pct_2024 - pct_2000 DESC) AS rank_by_rise
FROM wide
ORDER BY rank_by_rise;

-- name: press_by_group_2024
SELECT 'Education' AS group_type, r.education AS group_name,
       ROUND(100.0 * SUM(CASE WHEN c.answer = 3 THEN r.weight ELSE 0 END) / SUM(r.weight), 1) AS pct_hardly_any,
       COUNT(*) AS n
FROM confidence c JOIN respondents r ON r.respondent_id = c.respondent_id
WHERE c.institution = 'Press' AND r.year = 2024 AND r.education IS NOT NULL
GROUP BY r.education
UNION ALL
SELECT 'Age', r.age_group,
       ROUND(100.0 * SUM(CASE WHEN c.answer = 3 THEN r.weight ELSE 0 END) / SUM(r.weight), 1),
       COUNT(*)
FROM confidence c JOIN respondents r ON r.respondent_id = c.respondent_id
WHERE c.institution = 'Press' AND r.year = 2024 AND r.age_group IS NOT NULL
GROUP BY r.age_group;
