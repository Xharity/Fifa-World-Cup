-- =====================================================================
-- 02  Load the prepared model files (written by python/build_model.py)
-- =====================================================================
INSERT INTO dim_tournament SELECT year, host, winner, runner_up, third, fourth, teams, matches, goals, draws, past_90, shootouts,
    host_won, final, label FROM read_csv_auto('data/model/tournaments.csv', header = true);
INSERT INTO dim_team SELECT * FROM read_csv_auto('data/model/teams.csv', header = true);
INSERT INTO fact_match SELECT * FROM read_csv_auto('data/model/matches.csv', header = true);
INSERT INTO fact_team_match SELECT * FROM read_csv_auto('data/model/team_matches.csv', header = true);
INSERT INTO fact_placing SELECT * FROM read_csv_auto('data/model/placings.csv', header = true);
INSERT INTO fact_host SELECT * FROM read_csv_auto('data/model/hosts.csv', header = true);
INSERT INTO fact_international SELECT * FROM read_csv_auto('data/model/international.csv', header = true);
INSERT INTO fact_squad_2022 SELECT * FROM read_csv_auto('data/model/squads.csv', header = true);
INSERT INTO dim_group_2022 SELECT * FROM read_csv_auto('data/model/groups_2022.csv', header = true);
INSERT INTO dim_confederation SELECT * FROM read_csv_auto('data/model/confederations.csv', header = true);
INSERT INTO fact_sponsor SELECT * FROM read_csv_auto('data/model/sponsors.csv', header = true);
