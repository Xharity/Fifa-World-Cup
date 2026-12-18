-- =====================================================================
-- 04  Data quality checks
--     Blocking: the build stops if any fails.  Flag: reported to the reader.
-- =====================================================================
SELECT * FROM (
    SELECT 'Blocking' AS level, 'Match count per tournament agrees with the tournament file' AS check_name,
           (SELECT COUNT(*) FROM dim_tournament t
             WHERE t.matches <> (SELECT COUNT(*) FROM fact_match m WHERE m.year = t.year)) AS issues
    UNION ALL SELECT 'Blocking', 'Goals per tournament agree with the tournament file',
           (SELECT COUNT(*) FROM dim_tournament t JOIN read_csv_auto('data/raw/world_cups.csv', header = true) r ON r.Year = t.year
             WHERE t.goals <> r."Goals Scored")
    UNION ALL SELECT 'Blocking', 'Every match has two team rows',
           (SELECT COUNT(*) FROM (SELECT match_id FROM fact_team_match GROUP BY match_id HAVING COUNT(*) <> 2))
    UNION ALL SELECT 'Blocking', 'Every team has map coordinates',
           (SELECT COUNT(*) FROM dim_team WHERE lat IS NULL OR lon IS NULL)
    UNION ALL SELECT 'Blocking', 'Every winner, runner up and host is a known team',
           (SELECT COUNT(*) FROM (SELECT team FROM fact_placing UNION ALL SELECT team FROM fact_host) x
             LEFT JOIN dim_team d USING (team) WHERE d.team IS NULL)
    UNION ALL SELECT 'Blocking', 'Each tournament has one winner',
           (SELECT COUNT(*) FROM (SELECT year FROM fact_placing WHERE place = 1 GROUP BY year HAVING COUNT(*) <> 1))
    UNION ALL SELECT 'Blocking', 'No negative scores',
           (SELECT COUNT(*) FROM fact_match WHERE home_goals < 0 OR away_goals < 0)
               + (SELECT COUNT(*) FROM fact_international WHERE home_goals < 0 OR away_goals < 0)
    UNION ALL SELECT 'Blocking', 'Every 2022 team has a squad',
           (SELECT COUNT(*) FROM dim_group_2022 g WHERE NOT EXISTS (SELECT 1 FROM fact_squad_2022 s WHERE s.team = g.team))
    UNION ALL SELECT 'Blocking', 'No duplicate international match IDs',
           (SELECT COUNT(*) - COUNT(DISTINCT match_id) FROM fact_international)
    UNION ALL SELECT 'Blocking', 'Every team has a confederation',
           (SELECT COUNT(*) FROM dim_team d LEFT JOIN dim_confederation c USING (confederation) WHERE c.confederation IS NULL)
    UNION ALL SELECT 'Blocking', 'Every shootout has exactly one winner',
           (SELECT COUNT(*) FROM (SELECT match_id FROM fact_team_match WHERE in_shootout = 1 GROUP BY match_id HAVING SUM(shootout_win) <> 1))
    UNION ALL SELECT 'Blocking', 'Every sponsor row names a known tier',
           (SELECT COUNT(*) FROM fact_sponsor WHERE tier NOT IN ('FIFA Partner', 'World Cup Sponsor'))
    UNION ALL SELECT 'Flag', 'Tournament listed without results (2022, played after the data was compiled)',
           (SELECT COUNT(*) FROM read_csv_auto('data/raw/world_cups.csv', header = true) WHERE Winner IS NULL)
    UNION ALL SELECT 'Flag', 'Team names standardised (Germany FR, USA, Korea Republic, Soviet Union)',
           (SELECT COUNT(*) FROM read_csv_auto('data/raw/world_cups.csv', header = true)
             WHERE Winner IN ('Germany FR','USA','Korea Republic','Soviet Union') OR "Runners-Up" IN ('Germany FR','USA','Korea Republic','Soviet Union')
                OR Third IN ('Germany FR','USA','Korea Republic','Soviet Union') OR Fourth IN ('Germany FR','USA','Korea Republic','Soviet Union'))
    UNION ALL SELECT 'Flag', 'Matches decided by a penalty shootout',
           (SELECT COUNT(*) FROM fact_match WHERE decided_by = 'Penalties')
    UNION ALL SELECT 'Flag', 'Last international match date in the data',
           (SELECT CAST(strftime(MAX(date), '%Y%m%d') AS INTEGER) FROM fact_international)
) ORDER BY level, check_name;
