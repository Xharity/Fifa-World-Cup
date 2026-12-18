-- =====================================================================
-- 03  Analysis views used to check the report figures
-- =====================================================================
CREATE OR REPLACE VIEW v_tournament_summary AS
SELECT year, host, winner, teams, matches, goals, ROUND(goals / matches, 2) AS goals_per_match,
       ROUND(draws / matches, 3) AS draw_share, past_90, shootouts, host_won
FROM dim_tournament ORDER BY year;

CREATE OR REPLACE VIEW v_titles AS
SELECT team, COUNT(*) FILTER (WHERE place = 1) AS titles, COUNT(*) FILTER (WHERE place <= 2) AS finals,
       COUNT(*) AS top_four
FROM fact_placing GROUP BY team ORDER BY titles DESC, finals DESC;

CREATE OR REPLACE VIEW v_team_records AS
SELECT team, COUNT(*) AS matches, SUM(is_win) AS wins, ROUND(AVG(is_win), 3) AS win_rate,
       SUM(goals_for) AS goals_for, SUM(goals_against) AS goals_against, COUNT(DISTINCT year) AS tournaments
FROM fact_team_match GROUP BY team ORDER BY matches DESC;

CREATE OR REPLACE VIEW v_host_effect AS
SELECT CASE WHEN is_host = 1 THEN 'Host' ELSE 'Other teams' END AS side, COUNT(*) AS matches, SUM(is_win) AS wins,
       ROUND(AVG(is_win), 3) AS win_rate
FROM fact_team_match GROUP BY 1;

CREATE OR REPLACE VIEW v_international_venue AS
SELECT venue, COUNT(*) AS matches, ROUND(AVG(home_win), 3) AS home_win_rate
FROM fact_international GROUP BY venue;

CREATE OR REPLACE VIEW v_squad_leagues AS
SELECT league, COUNT(*) AS players FROM fact_squad_2022 GROUP BY league ORDER BY players DESC;

CREATE OR REPLACE VIEW v_scorelines AS
SELECT scoreline, COUNT(*) AS matches FROM fact_match GROUP BY scoreline ORDER BY matches DESC;

CREATE OR REPLACE VIEW v_phase_goals AS
SELECT phase, CASE WHEN year >= 1998 THEN '1998 to 2018' ELSE '1930 to 1994' END AS era, COUNT(*) AS matches,
       ROUND(AVG(goals), 2) AS goals_per_match, ROUND(AVG(CASE WHEN decided_by <> 'Normal time' THEN 1 ELSE 0 END), 3) AS past_90_share
FROM fact_match GROUP BY ALL ORDER BY era, phase;

CREATE OR REPLACE VIEW v_shootouts AS
SELECT team, SUM(in_shootout) AS played, SUM(shootout_win) AS won FROM fact_team_match GROUP BY team HAVING SUM(in_shootout) > 0
ORDER BY played DESC, won DESC;

CREATE OR REPLACE VIEW v_confederations AS
SELECT d.confederation, COUNT(*) AS matches, SUM(f.is_win) AS wins, ROUND(AVG(f.is_win), 3) AS win_rate,
       COUNT(DISTINCT f.team || f.year) AS appearances
FROM fact_team_match f JOIN dim_team d USING (team) GROUP BY d.confederation ORDER BY matches DESC;

CREATE OR REPLACE VIEW v_international_eras AS
SELECT era, COUNT(*) AS matches, ROUND(AVG(goals), 2) AS goals_per_match,
       ROUND(AVG(home_win) FILTER (WHERE venue = 'Home team at home'), 3) AS home_win_at_home
FROM fact_international GROUP BY era ORDER BY era;

CREATE OR REPLACE VIEW v_sponsors AS
SELECT year, tier, COUNT(*) AS deals, COUNT(*) FILTER (WHERE home_region = 'China') AS chinese_companies
FROM fact_sponsor GROUP BY year, tier ORDER BY year, tier;
