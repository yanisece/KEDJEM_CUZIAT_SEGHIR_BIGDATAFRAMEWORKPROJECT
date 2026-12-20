-- Gold: answers to the research question, computed by Trino on the silver Iceberg tables (catalog lakehouse = Polaris).
-- Run with src/gold.py. Each table is dropped and rebuilt: a rerun gives the same result.
-- "Team 1" = the team listed first (home_team). On neutral ground the listing carries no home advantage: it is the
-- control group. Net advantage = win % - loss % of team 1. Venue 'home_unverified' (team not in its own country) is
-- left out. Matches since 1950 only: earlier decades have too few neutral matches.

CREATE SCHEMA IF NOT EXISTS lakehouse.football_gold;

DROP TABLE IF EXISTS lakehouse.football_gold.home_advantage_by_decade;
CREATE TABLE lakehouse.football_gold.home_advantage_by_decade AS
SELECT
    decade,
    venue,
    count(*)                                              AS matches,
    round(avg(IF(result = 'H', 100e0, 0e0)), 2)           AS team1_win_pct,
    round(avg(IF(result = 'D', 100e0, 0e0)), 2)           AS draw_pct,
    round(avg(IF(result = 'A', 100e0, 0e0)), 2)           AS team1_loss_pct,
    round(avg(IF(result = 'H', 100e0, 0e0)) - avg(IF(result = 'A', 100e0, 0e0)), 2) AS net_advantage_pts,
    round(avg(goal_diff), 3)                              AS avg_goal_diff
FROM lakehouse.football_silver.matches
WHERE venue IN ('home', 'neutral') AND decade >= 1950
GROUP BY decade, venue;

DROP TABLE IF EXISTS lakehouse.football_gold.home_advantage_by_match_type;
CREATE TABLE lakehouse.football_gold.home_advantage_by_match_type AS
SELECT
    match_type,
    venue,
    count(*)                                              AS matches,
    round(avg(IF(result = 'H', 100e0, 0e0)), 2)           AS team1_win_pct,
    round(avg(IF(result = 'D', 100e0, 0e0)), 2)           AS draw_pct,
    round(avg(IF(result = 'A', 100e0, 0e0)), 2)           AS team1_loss_pct,
    round(avg(IF(result = 'H', 100e0, 0e0)) - avg(IF(result = 'A', 100e0, 0e0)), 2) AS net_advantage_pts
FROM lakehouse.football_silver.matches
WHERE venue IN ('home', 'neutral') AND decade >= 1950
GROUP BY match_type, venue;

-- Secondary question: does the team that shoots first win the penalty shootout more often?
DROP TABLE IF EXISTS lakehouse.football_gold.shootout_first_shooter;
CREATE TABLE lakehouse.football_gold.shootout_first_shooter AS
SELECT
    count(*)                                              AS shootouts,
    count_if(winner = first_shooter)                      AS first_shooter_wins,
    round(100e0 * count_if(winner = first_shooter) / count(*), 2) AS first_shooter_win_pct
FROM lakehouse.football_silver.shootouts
WHERE first_shooter IS NOT NULL
