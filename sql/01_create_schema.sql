-- =====================================================================
-- 01  Schema for the World Cup model
--     Dimensions: tournaments, teams, years.  Facts: matches, team matches, placings, hosts,
--     international matches and the 2022 squads and groups.
-- =====================================================================
CREATE OR REPLACE TABLE dim_tournament (
    year INTEGER PRIMARY KEY, host VARCHAR, winner VARCHAR, runner_up VARCHAR, third VARCHAR, fourth VARCHAR,
    teams INTEGER, matches INTEGER, goals INTEGER, draws INTEGER, past_90 INTEGER, shootouts INTEGER,
    host_won INTEGER, final VARCHAR, label VARCHAR);
CREATE OR REPLACE TABLE dim_team (
    team VARCHAR PRIMARY KEY, label VARCHAR, lat DOUBLE, lon DOUBLE, matches INTEGER, wins INTEGER, goals INTEGER,
    tournaments INTEGER, titles INTEGER, finals INTEGER, is_champion BOOLEAN, is_regular BOOLEAN, record_label VARCHAR,
    confederation VARCHAR);
CREATE OR REPLACE TABLE fact_match (
    match_id INTEGER PRIMARY KEY, year INTEGER, date DATE, stage VARCHAR, home_team VARCHAR, home_goals INTEGER,
    away_goals INTEGER, away_team VARCHAR, decided_by VARCHAR, host_at_home BOOLEAN, goals INTEGER, is_draw INTEGER,
    phase VARCHAR, scoreline VARCHAR, margin INTEGER, margin_band VARCHAR, result_text VARCHAR);
CREATE OR REPLACE TABLE fact_team_match (
    match_id INTEGER, year INTEGER, stage VARCHAR, team VARCHAR, opponent VARCHAR, goals_for INTEGER, goals_against INTEGER,
    result VARCHAR, is_win INTEGER, shootout_win INTEGER, in_shootout INTEGER, is_host INTEGER, side VARCHAR);
CREATE OR REPLACE TABLE fact_placing (year INTEGER, team VARCHAR, place INTEGER);
CREATE OR REPLACE TABLE fact_host (year INTEGER, team VARCHAR);
CREATE OR REPLACE TABLE fact_international (
    match_id INTEGER PRIMARY KEY, date DATE, year INTEGER, decade VARCHAR, tournament VARCHAR, home_team VARCHAR,
    home_goals INTEGER, away_goals INTEGER, away_team VARCHAR, venue VARCHAR, home_result VARCHAR, home_win INTEGER, is_friendly INTEGER,
    goals INTEGER, era VARCHAR, era_order INTEGER, match_type VARCHAR);
CREATE OR REPLACE TABLE fact_squad_2022 (
    player_id INTEGER PRIMARY KEY, team VARCHAR, position VARCHAR, player VARCHAR, captain INTEGER, age INTEGER,
    caps INTEGER, goals INTEGER, wc_goals INTEGER, league VARCHAR, club VARCHAR);
CREATE OR REPLACE TABLE dim_group_2022 (
    group_name VARCHAR, team VARCHAR PRIMARY KEY, fifa_ranking INTEGER, players INTEGER, avg_age DOUBLE, avg_caps DOUBLE,
    home_based INTEGER, label VARCHAR);
CREATE OR REPLACE TABLE dim_confederation (confederation VARCHAR PRIMARY KEY, region VARCHAR, conf_order INTEGER, label VARCHAR);
CREATE OR REPLACE TABLE fact_sponsor (year INTEGER, company VARCHAR, tier VARCHAR, hq_country VARCHAR, home_region VARCHAR,
    tier_mark VARCHAR, company_order INTEGER, tournaments_backed INTEGER);
