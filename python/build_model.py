"""Prepare the World Cup model tables from the raw files.
Cleans team and host names so every file uses one spelling, splits the joint 2002 host, reshapes matches into one row per team
per match, adds team coordinates for the map and writes the CSV files that Power BI and DuckDB load."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "model"
OUT.mkdir(parents=True, exist_ok=True)

# One spelling per team. West Germany results are already recorded as Germany in the match file, and Soviet Union matches as Russia.
NAMES = {"Germany FR": "Germany", "USA": "United States", "Korea Republic": "South Korea", "Soviet Union": "Russia"}
LABEL = {"Russia": "Soviet Union and Russia"}

# Approximate country centres (latitude, longitude) for the map.
COORD = {
    "Algeria": (28, 2), "Angola": (-12, 18), "Argentina": (-35, -64), "Australia": (-25, 134), "Austria": (47.5, 14.5),
    "Belgium": (50.6, 4.6), "Bolivia": (-17, -65), "Bosnia and Herzegovina": (44, 18), "Brazil": (-10, -52), "Bulgaria": (42.7, 25.3),
    "Cameroon": (5.5, 12.5), "Canada": (57, -100), "Chile": (-33, -71), "China": (35, 104), "Colombia": (4, -73), "Costa Rica": (10, -84),
    "Croatia": (45.3, 16), "Cuba": (21.7, -79.5), "Czech Republic": (49.8, 15.5), "Czechoslovakia": (49.3, 17), "DR Congo": (-3, 23),
    "Denmark": (56, 9.5), "East Germany": (52.5, 12.5), "Ecuador": (-1.5, -78), "Egypt": (26.5, 30), "El Salvador": (13.7, -89),
    "England": (52.5, -1.5), "France": (46.5, 2.5), "Germany": (51, 9.5), "Ghana": (7.9, -1.2), "Greece": (39.3, 22),
    "Haiti": (19, -72.5), "Honduras": (14.8, -86.5), "Hungary": (47.2, 19.5), "Iceland": (65, -18.5), "Indonesia": (-2.5, 118),
    "Iran": (32.5, 54), "Iraq": (33, 43.5), "Israel": (31.4, 35), "Italy": (42.8, 12.5), "Ivory Coast": (7.6, -5.5),
    "Jamaica": (18.1, -77.3), "Japan": (36.5, 138.5), "Kuwait": (29.3, 47.6), "Mexico": (23.5, -102), "Morocco": (31.8, -6.5),
    "Netherlands": (52.2, 5.5), "New Zealand": (-41.5, 172.5), "Nigeria": (9.5, 8), "North Korea": (40.2, 127), "Northern Ireland": (54.6, -6.7),
    "Norway": (61.5, 9), "Panama": (8.6, -80), "Paraguay": (-23.3, -58), "Peru": (-9.5, -75), "Poland": (52, 19.3), "Portugal": (39.6, -8),
    "Qatar": (25.3, 51.2), "Republic of Ireland": (53.2, -8), "Romania": (45.9, 24.9), "Russia": (57, 41), "Saudi Arabia": (24, 45),
    "Scotland": (56.8, -4.2), "Senegal": (14.4, -14.5), "Serbia": (44, 20.8), "Slovakia": (48.7, 19.6), "Slovenia": (46.1, 14.8),
    "South Africa": (-29, 25), "South Korea": (36.4, 127.9), "Spain": (40.2, -3.6), "Sweden": (62, 15.5), "Switzerland": (46.8, 8.2),
    "Togo": (8.6, 0.9), "Trinidad and Tobago": (10.5, -61.3), "Tunisia": (34, 9.5), "Turkey": (39, 35), "Ukraine": (49, 31.5),
    "United Arab Emirates": (24, 54), "United States": (39.5, -98.5), "Uruguay": (-32.8, -56), "Wales": (52.3, -3.7), "Yugoslavia": (44.5, 20.3),
    "Wales ": (52.3, -3.7),
}


# Each team's current confederation. Australia (AFC since 2006) and Israel (UEFA) are placed where they play today.
CONFEDS = {
    "UEFA": "Austria Belgium Bosnia_and_Herzegovina Bulgaria Croatia Czech_Republic Czechoslovakia Denmark East_Germany England France "
            "Germany Greece Hungary Iceland Israel Italy Netherlands Northern_Ireland Norway Poland Portugal Republic_of_Ireland Romania "
            "Russia Scotland Serbia Slovakia Slovenia Spain Sweden Switzerland Turkey Ukraine Wales Yugoslavia",
    "CONMEBOL": "Argentina Bolivia Brazil Chile Colombia Ecuador Paraguay Peru Uruguay",
    "CONCACAF": "Canada Costa_Rica Cuba El_Salvador Haiti Honduras Jamaica Mexico Panama Trinidad_and_Tobago United_States",
    "CAF": "Algeria Angola Cameroon DR_Congo Egypt Ghana Ivory_Coast Morocco Nigeria Senegal South_Africa Togo Tunisia",
    "AFC": "Australia China Indonesia Iran Iraq Japan Kuwait North_Korea Qatar Saudi_Arabia South_Korea United_Arab_Emirates",
    "OFC": "New_Zealand",
}
CONF_OF = {t.replace("_", " "): k for k, v in CONFEDS.items() for t in v.split()}
CONF_DIM = pd.DataFrame({
    "confederation": ["UEFA", "CONMEBOL", "CONCACAF", "CAF", "AFC", "OFC"],
    "region": ["Europe", "South America", "North and Central America", "Africa", "Asia", "Oceania"],
    "conf_order": range(1, 7)})


def clean(s):
    return s.replace(NAMES)


def main():
    # ---------------- tournaments (results finished up to 2018; 2022 is in the fixtures and squad files)
    wc = pd.read_csv(RAW / "world_cups.csv")
    wc = wc[wc["Winner"].notna()].copy()
    for c in ["Host Country", "Winner", "Runners-Up", "Third", "Fourth"]:
        wc[c] = clean(wc[c].str.strip())
    m = pd.read_csv(RAW / "world_cup_matches.csv")
    m["Home Team"], m["Away Team"] = clean(m["Home Team"].str.strip()), clean(m["Away Team"].str.strip())
    m["goals"] = m["Home Goals"] + m["Away Goals"]
    cond = m["Win Conditions"].fillna("")
    m["decided_by"] = np.select([cond.str.contains("penalties"), cond.eq("Golden goal"), cond.eq("Extra time")],
                                ["Penalties", "Golden goal", "Extra time"], "Normal time")
    m["is_draw"] = (m["Home Goals"] == m["Away Goals"]).astype(int)
    # Group matches (including the 1950 final round group) against knockout ties (1934 and 1938 "First round" were knockouts)
    m["phase"] = np.where(m["Stage"].str.contains("group", case=False) | m["Stage"].eq("Final round"), "Group", "Knockout")
    hi, lo = m[["Home Goals", "Away Goals"]].max(axis=1), m[["Home Goals", "Away Goals"]].min(axis=1)
    m["scoreline"] = hi.astype(str) + ":" + lo.astype(str)
    m["margin"] = hi - lo
    m["margin_band"] = np.select([m.margin == 0, m.margin == 1, m.margin == 2, m.margin == 3],
                                 ["Draw", "1 goal", "2 goals", "3 goals"], "4 goals or more")
    m = m.rename(columns={"ID": "match_id", "Year": "year", "Date": "date", "Stage": "stage", "Home Team": "home_team",
                          "Away Team": "away_team", "Home Goals": "home_goals", "Away Goals": "away_goals", "Host Team": "host_at_home"})

    finals = m[m.stage == "Final"].set_index("year")
    t = pd.DataFrame({
        "year": wc["Year"].astype(int), "host": wc["Host Country"],
        "winner": wc["Winner"], "runner_up": wc["Runners-Up"], "third": wc["Third"], "fourth": wc["Fourth"],
        "teams": wc["Qualified Teams"].astype(int)})
    agg = m.groupby("year").agg(matches=("match_id", "size"), goals=("goals", "sum"), draws=("is_draw", "sum"),
                                past_90=("decided_by", lambda s: (s != "Normal time").sum()),
                                shootouts=("decided_by", lambda s: (s == "Penalties").sum()))
    t = t.merge(agg, on="year")
    t["host_won"] = (t.host == t.winner).astype(int)

    def final_score(y):
        if y not in finals.index:  # 1950 was settled by a final round group, not a single final
            return "No final: decided by a final round group"
        f = finals.loc[y]
        s = f"{f.home_team} {f.home_goals}, {f.away_team} {f.away_goals}"
        if f.decided_by == "Penalties":
            s += " (penalties)"
        elif f.decided_by == "Extra time":
            s += " (after extra time)"
        return s
    t["final"] = t.year.map(final_score)
    t["label"] = t.year.astype(str) + " " + t.host
    t.to_csv(OUT / "tournaments.csv", index=False)

    # Top four placings, one row per team per tournament
    pl = t.melt(id_vars="year", value_vars=["winner", "runner_up", "third", "fourth"], var_name="place_name", value_name="team")
    pl["place"] = pl.place_name.map({"winner": 1, "runner_up": 2, "third": 3, "fourth": 4})
    pl[["year", "team", "place"]].sort_values(["year", "place"]).to_csv(OUT / "placings.csv", index=False)

    # Hosts, one row per host country (2002 had two)
    HOST_TEAMS = {"Korea/Japan": ["South Korea", "Japan"]}  # the joint 2002 host is split into its two teams
    hosts = pd.DataFrame([(r.year, h) for r in t.itertuples() for h in HOST_TEAMS.get(r.host, [r.host])], columns=["year", "team"])
    hosts.to_csv(OUT / "hosts.csv", index=False)

    # ---------------- matches, plus one row per team per match
    m["result_text"] = m.home_team + " " + m.home_goals.astype(str) + ", " + m.away_team + " " + m.away_goals.astype(str)
    m[["match_id", "year", "date", "stage", "home_team", "home_goals", "away_goals", "away_team", "decided_by", "host_at_home",
       "goals", "is_draw", "phase", "scoreline", "margin", "margin_band", "result_text"]].to_csv(OUT / "matches.csv", index=False)
    pd.DataFrame({"margin_band": ["Draw", "1 goal", "2 goals", "3 goals", "4 goals or more"], "band_order": range(1, 6)}).to_csv(
        OUT / "margins.csv", index=False)
    rows = []
    shoot_winner = m["Win Conditions"].fillna("").str.extract(r"^(.*) win on penalties")[0]
    for r, sw in zip(m.itertuples(), shoot_winner):
        for team, opp, gf, ga in [(r.home_team, r.away_team, r.home_goals, r.away_goals), (r.away_team, r.home_team, r.away_goals, r.home_goals)]:
            res = "Win" if gf > ga else "Loss" if gf < ga else "Draw"
            rows.append((r.match_id, r.year, r.stage, team, opp, gf, ga, res, int(res == "Win"),
                         int(isinstance(sw, str) and sw.strip() == team), int(isinstance(sw, str))))
    tm = pd.DataFrame(rows, columns=["match_id", "year", "stage", "team", "opponent", "goals_for", "goals_against", "result", "is_win",
                                     "shootout_win", "in_shootout"])
    host_pairs = set(zip(hosts.year, hosts.team))
    tm["is_host"] = [int((y, team) in host_pairs) for y, team in zip(tm.year, tm.team)]
    tm["side"] = np.where(tm.is_host == 1, "Host", "Other teams")
    tm.to_csv(OUT / "team_matches.csv", index=False)

    # ---------------- teams with coordinates and all time records
    teams = sorted(set(tm.team) | set(pl.team) | set(hosts.team))
    missing = [x for x in teams if x not in COORD]
    if missing:
        raise SystemExit(f"no coordinates for {missing}")
    rec = tm.groupby("team").agg(matches=("match_id", "size"), wins=("is_win", "sum"), goals=("goals_for", "sum"),
                                 tournaments=("year", "nunique"))
    titles = pl[pl.place == 1].team.value_counts()
    finals_n = pl[pl.place <= 2].team.value_counts()
    tdf = pd.DataFrame({"team": teams})
    tdf["label"] = tdf.team.map(lambda x: LABEL.get(x, x))
    tdf["lat"] = tdf.team.map(lambda x: COORD[x][0])
    tdf["lon"] = tdf.team.map(lambda x: COORD[x][1])
    tdf = tdf.merge(rec, on="team", how="left").fillna({"matches": 0, "wins": 0, "goals": 0, "tournaments": 0})
    tdf["titles"] = tdf.team.map(titles).fillna(0).astype(int)
    tdf["finals"] = tdf.team.map(finals_n).fillna(0).astype(int)
    for c in ["matches", "wins", "goals", "tournaments"]:
        tdf[c] = tdf[c].astype(int)
    tdf["is_champion"] = tdf.titles > 0
    tdf["is_regular"] = tdf.matches >= 40
    tdf["record_label"] = tdf.label + " (" + tdf.matches.astype(str) + ")"
    tdf["confederation"] = tdf.team.map(CONF_OF)
    if tdf.confederation.isna().any():
        raise SystemExit(f"no confederation for {tdf[tdf.confederation.isna()].team.tolist()}")
    tdf.to_csv(OUT / "teams.csv", index=False)

    pd.DataFrame({"year": t.year}).to_csv(OUT / "years.csv", index=False)
    CONF_DIM.assign(label=CONF_DIM.confederation + " (" + CONF_DIM.region + ")").to_csv(OUT / "confederations.csv", index=False)
    pd.DataFrame({"decided_by": ["Normal time", "Extra time", "Golden goal", "Penalties"], "decided_order": [1, 2, 3, 4]}).to_csv(
        OUT / "decided.csv", index=False)

    # ---------------- international football, 1872 to 2022
    im = pd.read_csv(RAW / "international_matches.csv")
    im["year"] = im.Date.str[:4].astype(int)
    im["decade"] = (im.year // 10 * 10).astype(str) + "s"
    im["home_result"] = np.select([im["Home Goals"] > im["Away Goals"], im["Home Goals"] < im["Away Goals"]], ["Home win", "Away win"], "Draw")
    im["venue"] = np.where(im["Home Stadium"], "Home team at home", "Neutral venue")
    im["is_friendly"] = (im.Tournament == "Friendly").astype(int)
    im = im.rename(columns={"ID": "match_id", "Tournament": "tournament", "Date": "date", "Home Team": "home_team", "Away Team": "away_team",
                            "Home Goals": "home_goals", "Away Goals": "away_goals"})
    im["home_win"] = (im.home_result == "Home win").astype(int)
    im["goals"] = im.home_goals + im.away_goals
    edges = [(1872, 1919), (1920, 1949), (1950, 1969), (1970, 1989), (1990, 2009), (2010, 2022)]
    im["era"] = ""
    im["era_order"] = 0
    for k, (a, b) in enumerate(edges, 1):
        sel = im.year.between(a, b)
        im.loc[sel, "era"] = f"{a} to {b}"
        im.loc[sel, "era_order"] = k
    im["match_type"] = np.where(im.is_friendly == 1, "Friendly", "Competitive")
    im[["match_id", "date", "year", "decade", "tournament", "home_team", "home_goals", "away_goals", "away_team", "venue", "home_result",
        "home_win", "is_friendly", "goals", "era", "era_order", "match_type"]].to_csv(OUT / "international.csv", index=False)

    # ---------------- FIFA commercial partners (researched, not part of the match files: see README sources)
    sp = pd.read_csv(ROOT / "data" / "research" / "sponsors.csv")
    sp["tier_mark"] = np.where(sp.tier == "FIFA Partner", "Partner", "Sponsor")
    # Order the matrix rows: partners before sponsors, then brands present at more tournaments, then earliest year, then name
    meta = sp.groupby("company").agg(p=("tier", lambda t: int((t != "FIFA Partner").all())), n=("year", "nunique"), f=("year", "min"))
    meta["key"] = meta.index.str.lower()
    ordered = meta.sort_values(["p", "n", "f", "key"], ascending=[True, False, True, True]).index
    sp["company_order"] = sp.company.map({c: k for k, c in enumerate(ordered, 1)})
    sp["tournaments_backed"] = sp.company.map(meta.n)
    sp.to_csv(OUT / "sponsors.csv", index=False)

    # ---------------- Qatar 2022 squads and groups
    sq = pd.read_csv(RAW / "2022_world_cup_squads.csv", encoding="latin1")
    sq["captain"] = sq.Player.str.contains(r"\(captain\)").astype(int)
    sq["player"] = sq.Player.str.replace(r"\s*\(captain\)", "", regex=True).str.strip()
    sq = sq.rename(columns={"ID": "player_id", "Team": "team", "Position": "position", "Age": "age", "Caps": "caps", "Goals": "goals",
                            "WC Goals": "wc_goals", "League": "league", "Club": "club"})
    sq[["player_id", "team", "position", "player", "captain", "age", "caps", "goals", "wc_goals", "league", "club"]].to_csv(
        OUT / "squads.csv", index=False, encoding="utf-8")
    gr = pd.read_csv(RAW / "2022_world_cup_groups.csv").rename(columns={"Group": "group_name", "Team": "team", "FIFA Ranking": "fifa_ranking"})
    gs = sq.groupby("team").agg(players=("player_id", "size"), avg_age=("age", "mean"), avg_caps=("caps", "mean"),
                                abroad=("league", lambda s: 0))
    home_league = sq.assign(home=sq.league == sq.team).groupby("team").home.sum()
    gr = gr.merge(gs[["players", "avg_age", "avg_caps"]].round(2), left_on="team", right_index=True)
    gr["home_based"] = gr.team.map(home_league).astype(int)
    gr["label"] = "Group " + gr.group_name + "  " + gr.team
    gr.to_csv(OUT / "groups_2022.csv", index=False)
    print("model written:", {f.name: sum(1 for _ in open(f, encoding="utf-8")) - 1 for f in sorted(OUT.glob("*.csv"))})


if __name__ == "__main__":
    main()
