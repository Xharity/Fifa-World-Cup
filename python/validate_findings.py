"""Recalculate every figure quoted on the report pages and in the README straight from the raw files, and compare it with the
figure written in the text. Also cross check a few against the DuckDB model. Prints one line per figure and stops on a mismatch."""
import re
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
FIX = {"Germany FR": "Germany", "USA": "United States", "Korea Republic": "South Korea", "Soviet Union": "Russia"}

wc = pd.read_csv(RAW / "world_cups.csv").replace(FIX)
wc = wc[wc.Winner.notna()]
m = pd.read_csv(RAW / "world_cup_matches.csv").replace(FIX)
im = pd.read_csv(RAW / "international_matches.csv")
sq = pd.read_csv(RAW / "2022_world_cup_squads.csv", encoding="latin1")
gr = pd.read_csv(RAW / "2022_world_cup_groups.csv")

m["goals"] = m["Home Goals"] + m["Away Goals"]
cond = m["Win Conditions"].fillna("")
long = pd.concat([
    pd.DataFrame({"year": m.Year, "team": m["Home Team"], "gf": m["Home Goals"], "ga": m["Away Goals"]}),
    pd.DataFrame({"year": m.Year, "team": m["Away Team"], "gf": m["Away Goals"], "ga": m["Home Goals"]})])
long["win"] = (long.gf > long.ga).astype(int)
hosts = {r.Year: r["Host Country"].replace("Korea/Japan", "South Korea Japan") for _, r in wc.iterrows()}
long["host"] = [t in hosts[y] for t, y in zip(long.team, long.year)]
rec = long.groupby("team").agg(p=("win", "size"), w=("win", "sum"))
gpm = (wc["Goals Scored"] / wc["Matches Played"]).round(2).set_axis(wc.Year)
titles = wc.Winner.value_counts()
finals = pd.concat([wc.Winner, wc["Runners-Up"]]).value_counts()
EUROPE = {"Italy", "Germany", "France", "England", "Spain"}
SOUTH_AMERICA = {"Brazil", "Uruguay", "Argentina"}


def titles_by(year):
    return wc[wc.Year <= year].Winner.value_counts()


h, o = long[long.host], long[~long.host]
h02 = h[h.year >= 2002]
im_home = im[im["Home Stadium"]]
im_neutral = im[~im["Home Stadium"]]
abroad = (sq.League != sq.Team).sum()
big5 = sq.League.isin(["England", "Spain", "Germany", "Italy", "France"]).sum()
age = sq.groupby("Team").Age.mean()
home_based = sq[sq.League == sq.Team].groupby("Team").size()
draws = (m["Home Goals"] == m["Away Goals"])
dshare = draws.groupby(m.Year).mean()
past90 = cond.ne("")
pens = cond.str.contains("penalties")

FIGURES = [
    ("Tournaments with results, 1930 to 2018", len(wc), 21),
    ("Brazil titles", titles["Brazil"], 5),
    ("Germany titles", titles["Germany"], 4),
    ("Italy titles", titles["Italy"], 4),
    ("Different winners", wc.Winner.nunique(), 8),
    ("Titles won by European teams", wc.Winner.isin(EUROPE).sum(), 12),
    ("Titles won by South American teams", wc.Winner.isin(SOUTH_AMERICA).sum(), 9),
    ("Teams in 1930", int(wc.set_index("Year").loc[1930, "Qualified Teams"]), 13),
    ("First year with 32 teams", int(wc[wc["Qualified Teams"] == 32].Year.min()), 1998),
    ("Goals per match 1954", gpm[1954], 5.38),
    ("Highest goals per match was 1954", int(gpm.idxmax()), 1954),
    ("Goals per match 2018", gpm[2018], 2.64),
    ("Lowest goals per match since 1962", gpm[gpm.index >= 1962].min(), 2.21),
    ("Year of that low", int(gpm[gpm.index >= 1962].idxmin()), 1990),
    ("Highest goals per match since 1962", gpm[gpm.index >= 1962].max(), 2.97),
    ("Year of that high", int(gpm[gpm.index >= 1962].idxmax()), 1970),
    ("Matches 1930 to 2018", len(m), 900),
    ("Goals per match, all matches", round(m.goals.mean(), 2), 2.83),
    ("Brazil sole leader of titles from 1994 (Brazil count)", titles_by(1994)["Brazil"], 4),
    ("Next best count in 1994", titles_by(1994).drop("Brazil").max(), 3),
    ("Brazil not sole leader in 1990 (tie at the top)", int((titles_by(1990) == titles_by(1990).max()).sum() > 1), 1),
    ("Brazil leads alone at every tournament from 1994", int(all((titles_by(y).idxmax() == "Brazil") and (titles_by(y) == titles_by(y).max()).sum() == 1
                                                                 for y in wc.Year if y >= 1994)), 1),
    ("Italy reached four titles in", int(wc[wc.Winner == "Italy"].Year.max()), 2006),
    ("Germany reached four titles in", int(wc[wc.Winner == "Germany"].Year.max()), 2014),
    ("Brazil matches", rec.loc["Brazil", "p"], 109),
    ("Germany matches", rec.loc["Germany", "p"], 109),
    ("Most matches by any team", rec.p.max(), 109),
    ("Brazil wins", rec.loc["Brazil", "w"], 73),
    ("Brazil win rate %", round(rec.loc["Brazil", "w"] / rec.loc["Brazil", "p"] * 100, 1), 67.0),
    ("Best win rate, 40 or more matches", (rec.w / rec.p)[rec.p >= 40].idxmax(), "Brazil"),
    ("Teams with 40 or more matches", int((rec.p >= 40).sum()), 13),
    ("Mexico matches", rec.loc["Mexico", "p"], 57),
    ("Mexico wins", rec.loc["Mexico", "w"], 16),
    ("Mexico win rate %", round(rec.loc["Mexico", "w"] / rec.loc["Mexico", "p"] * 100, 1), 28.1),
    ("Lowest win rate among 40 or more", (rec.w / rec.p)[rec.p >= 40].idxmin(), "Mexico"),
    ("Germany finals", finals["Germany"], 8),
    ("Brazil finals", finals["Brazil"], 7),
    ("Germany finals lost", int((wc["Runners-Up"] == "Germany").sum()), 4),
    ("Netherlands finals", finals["Netherlands"], 3),
    ("Netherlands titles", int(titles.get("Netherlands", 0)), 0),
    ("Netherlands final years", ", ".join(map(str, wc[wc["Runners-Up"] == "Netherlands"].Year)), "1974, 1978, 2010"),
    ("Host champions", int((wc["Host Country"] == wc.Winner).sum()), 6),
    ("Host champion years", ", ".join(map(str, wc[wc["Host Country"] == wc.Winner].Year)), "1930, 1934, 1966, 1974, 1978, 1998"),
    ("Most recent host champion", wc[wc["Host Country"] == wc.Winner].iloc[-1].Winner, "France"),
    ("Finals settled on penalties", int((pens & (m.Stage == "Final")).sum()), 2),
    ("Teams that reached a final", int(finals.size), 13),
    ("Host matches", len(h), 118),
    ("Host wins", h.win.sum(), 74),
    ("Host win rate %", round(h.win.mean() * 100, 1), 62.7),
    ("Other teams' win rate %", round(o.win.mean() * 100, 1), 37.3),
    ("Host matches since 2002", len(h02), 33),
    ("Host wins since 2002", h02.win.sum(), 16),
    ("Host win rate since 2002 %", round(h02.win.mean() * 100, 1), 48.5),
    ("International matches", len(im), 17769),
    ("International first year", int(im.Date.str[:4].min()), 1872),
    ("International last year", int(im.Date.str[:4].max()), 2022),
    ("International matches at home", len(im_home), 14304),
    ("Home win rate at home %", round((im_home["Home Goals"] > im_home["Away Goals"]).mean() * 100, 1), 50.0),
    ("First named team win rate at neutral venues %", round((im_neutral["Home Goals"] > im_neutral["Away Goals"]).mean() * 100, 1), 41.7),
    ("Difference in points, rounded", round(((im_home["Home Goals"] > im_home["Away Goals"]).mean()
                                             - (im_neutral["Home Goals"] > im_neutral["Away Goals"]).mean()) * 100), 8),
    ("Matches beyond 90 minutes", int(past90.sum()), 62),
    ("Penalty shootouts", int(pens.sum()), 30),
    ("First shootout year", int(m[pens].Year.min()), 1982),
    ("Matches past 90 minutes in 1990", int(past90[m.Year == 1990].sum()), 8),
    ("Matches past 90 minutes in 2014", int(past90[m.Year == 2014].sum()), 8),
    ("Most matches past 90 minutes in one tournament", int(past90.groupby(m.Year).sum().max()), 8),
    ("Shootouts in 1990", int(pens[m.Year == 1990].sum()), 4),
    ("Shootouts in 2014", int(pens[m.Year == 2014].sum()), 4),
    ("Draw share 1930 %", round(dshare[1930] * 100, 1), 0.0),
    ("Peak draw share %", round(dshare.max() * 100, 1), 32.7),
    ("Peak draw share year", int(dshare.idxmax()), 1982),
    ("Draw share 2014 %", round(dshare[2014] * 100, 1), 20.3),
    ("Draw share 2018 %", round(dshare[2018] * 100, 1), 20.3),
    ("Draw share all matches %", round(draws.mean() * 100, 1), 22.1),
    ("2022 teams", sq.Team.nunique(), 32),
    ("2022 players", len(sq), 831),
    ("Players at clubs in England", int((sq.League == "England").sum()), 158),
    ("Spain league players", int((sq.League == "Spain").sum()), 86),
    ("Germany league players", int((sq.League == "Germany").sum()), 81),
    ("Italy league players", int((sq.League == "Italy").sum()), 70),
    ("France league players", int((sq.League == "France").sum()), 58),
    ("Top league for players", sq.League.value_counts().idxmax(), "England"),
    ("Players in five European leagues", int(big5), 453),
    ("Share in five European leagues %", round(big5 / len(sq) * 100, 1), 54.5),
    ("Players abroad", int(abroad), 550),
    ("Players abroad %", round(abroad / len(sq) * 100, 1), 66.2),
    ("Qatar players at home", int(home_based.get("Qatar", 0)), 26),
    ("Qatar squad size", int((sq.Team == "Qatar").sum()), 26),
    ("Saudi Arabia players at home", int(home_based.get("Saudi Arabia", 0)), 26),
    ("Saudi Arabia squad size", int((sq.Team == "Saudi Arabia").sum()), 26),
    ("Youngest squad", age.idxmin(), "Ghana"),
    ("Ghana average age", round(age["Ghana"], 1), 24.7),
    ("Oldest squad", age.idxmax(), "Iran"),
    ("Iran average age", round(age["Iran"], 1), 28.9),
    ("Average age, all players", round(sq.Age.mean(), 1), 27.0),
    ("Spain FIFA rank", int(gr.set_index("Team").loc["Spain", "FIFA Ranking"]), 7),
    ("Spain youngest squad position", int(age.rank().loc["Spain"]), 4),
    ("Spain average age", round(age["Spain"], 1), 25.7),
    ("Brazil FIFA rank", int(gr.set_index("Team").loc["Brazil", "FIFA Ranking"]), 1),
    ("Brazil players at home", int(home_based.get("Brazil", 0)), 3),
    ("Brazil squad size", int((sq.Team == "Brazil").sum()), 26),
    ("Argentina FIFA rank", int(gr.set_index("Team").loc["Argentina", "FIFA Ranking"]), 3),
    ("Argentina players at home", int(home_based.get("Argentina", 0)), 1),
    ("Most caps", int(sq.Caps.max()), 191),
    ("Most capped player", re.sub(r"\s*\(captain\)", "", sq.loc[sq.Caps.idxmax(), "Player"]).strip(), "Cristiano Ronaldo"),
    ("Seven youngest squads", ", ".join(age.nsmallest(7).index), "Ghana, United States, Ecuador, Spain, Senegal, Cameroon, Morocco"),
    ("Eighth youngest is clear of the seventh", int(age.sort_values().iloc[7] > age.sort_values().iloc[6]), 1),
    ("Seven oldest squads", ", ".join(sorted(age.nlargest(7).index)), "Argentina, Belgium, Brazil, Iran, Mexico, Tunisia, Uruguay"),
    ("Eighth oldest is clear of the seventh", int(age.sort_values().iloc[-8] < age.sort_values().iloc[-7]), 1),
    ("Teams that played at least one World Cup match", int(long.team.nunique()), 81),
    ("Total World Cup goals", int(m.goals.sum()), 2548),
    ("Tournament without results in the file", int(pd.read_csv(RAW / "world_cups.csv").Winner.isna().sum()), 1),
]

# ---------------- deeper analysis pages
hi, lo = m[["Home Goals", "Away Goals"]].max(axis=1), m[["Home Goals", "Away Goals"]].min(axis=1)
score = hi.astype(str) + ":" + lo.astype(str)
margin = hi - lo
phase = np.where(m.Stage.str.contains("group", case=False) | m.Stage.eq("Final round"), "Group", "Knockout")
gm = lambda sel: round(m[sel].goals.mean(), 2)  # noqa: E731
early, late = m.Year <= 1994, m.Year >= 1998
shoot = []
for _, r in m[pens].iterrows():
    w = r["Win Conditions"].split(" win on penalties")[0].strip()
    shoot += [(w, 1), (r["Away Team"] if r["Home Team"] == w else r["Home Team"], 0)]
sh = pd.DataFrame(shoot, columns=["team", "won"]).groupby("team").won.agg(["size", "sum"])
hostwins = long[long.host].groupby("year").win.sum()
hostmatches = long[long.host].groupby("year").win.size()
CONF = {}
import importlib.util
spec = importlib.util.spec_from_file_location("bm", ROOT / "python" / "build_model.py"); bm = importlib.util.module_from_spec(spec); spec.loader.exec_module(bm)
long["conf"] = long.team.map(bm.CONF_OF)
per = long.groupby(["year", "conf"]).team.nunique().unstack(fill_value=0)
apps = long.groupby(["conf", "year"]).team.nunique().groupby("conf").sum()
cw = long.groupby("conf").win.mean()
pl = pd.concat([wc[["Year", c]].rename(columns={c: "team"}).assign(place=k) for k, c in enumerate(["Winner", "Runners-Up", "Third", "Fourth"], 1)])
pl["conf"] = pl.team.map(bm.CONF_OF)
im["goals"] = im["Home Goals"] + im["Away Goals"]
im["yr"] = im.Date.str[:4].astype(int)
im["era"] = pd.cut(im.yr, [1871, 1919, 1949, 1969, 1989, 2009, 2022])
eh = im[im["Home Stadium"]].groupby("era", observed=True).apply(lambda d: (d["Home Goals"] > d["Away Goals"]).mean())
eg = im.groupby("era", observed=True).goals.mean()
en = im.groupby("era", observed=True).size()
hw = lambda d: round((d["Home Goals"] > d["Away Goals"]).mean() * 100, 1)  # noqa: E731
sp = pd.read_csv(ROOT / "data" / "research" / "sponsors.csv")
yrs = sp.groupby("company").year.nunique()
part = sp[sp.tier == "FIFA Partner"]
FIGURES += [
    ("1:0 matches", int((score == "1:0").sum()), 172), ("2:1 matches", int((score == "2:1").sum()), 141),
    ("2:0 matches", int((score == "2:0").sum()), 99), ("Most common score", score.value_counts().idxmax(), "1:0"),
    ("Draws", int((margin == 0).sum()), 199), ("Won by one goal", int((margin == 1).sum()), 357),
    ("Drawn or one goal", int((margin <= 1).sum()), 556), ("Drawn or one goal %", round((margin <= 1).mean() * 100, 1), 61.8),
    ("Won by five or more", int((margin >= 5).sum()), 37), ("Scoreless matches", int((m.goals == 0).sum()), 71),
    ("Biggest winning margin", int(margin.max()), 9), ("Matches with that margin", int((margin == margin.max()).sum()), 3),
    ("Most recent of those", f"{m[margin == 9].sort_values('Year').iloc[-1]['Home Team']} {score[margin == 9].iloc[-1]} "
                             f"{m[margin == 9].sort_values('Year').iloc[-1]['Away Team']} {m[margin == 9].Year.max()}", "Hungary 10:1 El Salvador 1982"),
    ("Knockout goals per match 1930 to 1994", gm(early & (phase == "Knockout")), 3.73),
    ("Group goals per match 1930 to 1994", gm(early & (phase == "Group")), 2.80),
    ("Knockout goals per match since 1998", gm(late & (phase == "Knockout")), 2.42),
    ("Group goals per match since 1998", gm(late & (phase == "Group")), 2.54),
    ("Knockout matches since 1998 past 90 minutes share", round(past90[late & (phase == "Knockout")].mean(), 3), 0.333),
    ("Germany shootouts played and won", f"{sh.loc['Germany', 'size']} {sh.loc['Germany', 'sum']}", "4 4"),
    ("Argentina shootouts played and won", f"{sh.loc['Argentina', 'size']} {sh.loc['Argentina', 'sum']}", "5 4"),
    ("England, Spain, Italy shootouts", " ".join(f"{sh.loc[t, 'size']}/{sh.loc[t, 'sum']}" for t in ("England", "Spain", "Italy")), "4/1 4/1 4/1"),
    ("Teams with two or more shootouts", ", ".join(sorted(sh[sh["size"] >= 2].index)),
     "Argentina, Brazil, Costa Rica, Croatia, England, France, Germany, Italy, Mexico, Netherlands, Republic of Ireland, Romania, Russia, Spain"),
    ("Mexico and Romania shootouts", " ".join(f"{sh.loc[t, 'size']}/{sh.loc[t, 'sum']}" for t in ("Mexico", "Romania")), "2/0 2/0"),
    ("Host won every match in 1930", int(hostwins[1930] == hostmatches[1930]), 1),
    ("Years where hosts won only one match", ", ".join(map(str, hostwins[hostwins == 1].index)), "1938, 1982, 1994, 2010"),
    ("No host won zero matches", int(hostwins.min()), 1),
    ("UEFA team appearances", int(apps["UEFA"]), 246), ("All team appearances", int(apps.sum()), 457),
    ("UEFA appearance share %", round(apps["UEFA"] / apps.sum() * 100, 1), 53.8), ("CONMEBOL appearances", int(apps["CONMEBOL"]), 85),
    ("Africa, Asia, CONCACAF places since 1998, min", int(per.loc[1998:, ["AFC", "CAF", "CONCACAF"]].sum(axis=1).min()), 12),
    ("Africa, Asia, CONCACAF places since 1998, max", int(per.loc[1998:, ["AFC", "CAF", "CONCACAF"]].sum(axis=1).max()), 14),
    ("Max African teams up to 1978", int(per.loc[:1978, "CAF"].max()), 1), ("Max Asian teams up to 1978", int(per.loc[:1978, "AFC"].max()), 1),
    ("Min African teams since 1998", int(per.loc[1998:, "CAF"].min()), 5), ("Min Asian teams since 1998", int(per.loc[1998:, "AFC"].min()), 4),
    ("African and Asian teams 2018", int(per.loc[2018, ["CAF", "AFC"]].sum()), 10),
    ("Non UEFA or CONMEBOL places 2018", int(per.loc[2018, ["AFC", "CAF", "CONCACAF", "OFC"]].sum()), 13),
    ("CONMEBOL win rate %", round(cw["CONMEBOL"] * 100, 1), 48.6), ("UEFA win rate %", round(cw["UEFA"] * 100, 1), 43.4),
    ("CAF win rate %", round(cw["CAF"] * 100, 1), 20.4), ("AFC win rate %", round(cw["AFC"] * 100, 1), 15.6),
    ("Top four places outside UEFA and CONMEBOL", int((~pl.conf.isin(["UEFA", "CONMEBOL"])).sum()), 2),
    ("Those places", ", ".join(f"{r.team} {r.place} {r.Year}" for r in pl[~pl.conf.isin(["UEFA", "CONMEBOL"])].sort_values("Year").itertuples()),
     "United States 3 1930, South Korea 4 2002"),
    ("Different UEFA teams", int(long[long.conf == "UEFA"].team.nunique()), 36),
    ("Different CONMEBOL teams", int(long[long.conf == "CONMEBOL"].team.nunique()), 9),
    ("CONMEBOL titles", int(wc.Winner.isin(SOUTH_AMERICA).sum()), 9),
    ("Confederations represented", int(long.conf.nunique()), 6),
    ("Competitions in international data", int(im.Tournament.nunique()), 90),
    ("Friendly share %", round((im.Tournament == "Friendly").mean() * 100, 1), 44.3),
    ("Friendlies", int((im.Tournament == "Friendly").sum()), 7871),
    ("World Cup qualifiers", int((im.Tournament == "FIFA World Cup qualification").sum()), 3541),
    ("Second largest competition", im.Tournament.value_counts().index[1], "FIFA World Cup qualification"),
    ("Goals per match before 1920", round(eg.iloc[0], 2), 4.28), ("Goals per match 1970 to 1989", round(eg.iloc[3], 2), 2.53),
    ("Lowest goals per match since 1970", round(eg.iloc[3:].min(), 2), 2.53), ("Highest goals per match since 1970", round(eg.iloc[3:].max(), 2), 2.69),
    ("Lowest home win rate at home by era %", round(eh.min() * 100, 1), 49.2), ("Highest home win rate at home by era %", round(eh.max() * 100, 1), 52.0),
    ("Competitive home win at home %", hw(im[im["Home Stadium"] & (im.Tournament != "Friendly")]), 51.8),
    ("Friendly home win at home %", hw(im[im["Home Stadium"] & (im.Tournament == "Friendly")]), 48.0),
    ("Matches 1990 to 2009", int(en.iloc[4]), 6083), ("Busiest era is 1990 to 2009", int(en.values.argmax()), 4),
    ("Matches 2010 to 2022", int(en.iloc[5]), 3977),
    ("International goals per match, all", round(im.goals.mean(), 2), 2.89),
    ("Bayern Munich players", int((sq.Club == "Bayern Munich").sum()), 17), ("Top club", sq.Club.value_counts().idxmax(), "Bayern Munich"),
    ("Manchester City and Barcelona players", f"{(sq.Club == 'Manchester City').sum()} {(sq.Club == 'Barcelona').sum()}", "16 16"),
    ("Deals per tournament", " ".join(str(v) for v in sp.groupby("year").size()), "14 14 12 14"),
    ("Partners at all four", ", ".join(sorted(part.groupby("company").year.nunique().loc[lambda s: s == 4].index, key=str.lower)),
     "adidas, Coca-Cola, Hyundai Kia, Visa"),
    ("Sponsors at all four", ", ".join(sorted(sp[sp.tier != "FIFA Partner"].groupby("company").year.nunique().loc[lambda s: s == 4].index)),
     "Budweiser, McDonald's"),
    ("Brands at all four", int((yrs == 4).sum()), 6), ("Brands in total", int(sp.company.nunique()), 25),
    ("Partners 2022", int(((sp.year == 2022) & (sp.tier == "FIFA Partner")).sum()), 7),
    ("Chinese companies by year", " ".join(str(v) for v in sp[sp.home_region == "China"].groupby("year").size()), "1 1 4 4"),
    ("Only Chinese company 2010 and 2014", ", ".join(sorted(sp[(sp.home_region == "China") & (sp.year <= 2014)].company.unique())), "Yingli Solar"),
    ("Chinese companies 2018", ", ".join(sorted(sp[(sp.home_region == "China") & (sp.year == 2018)].company)), "Hisense, Mengniu, Vivo, Wanda Group"),
    ("Chinese companies 2022 same as 2018", int(set(sp[(sp.home_region == "China") & (sp.year == 2018)].company) == set(sp[(sp.home_region == "China") & (sp.year == 2022)].company)), 1),
    ("Gulf and Chinese deals 2022", int(sp[(sp.year == 2022) & sp.home_region.isin(["China", "Middle East"])].shape[0]), 6),
    ("Gulf and Chinese deals 2010", int(sp[(sp.year == 2010) & sp.home_region.isin(["China", "Middle East"])].shape[0]), 2),
    ("Last year for Emirates and Sony", " ".join(str(sp[sp.company == c].year.max()) for c in ("Emirates", "Sony")), "2014 2014"),
    ("First year for Qatar Airways and Wanda Group", " ".join(str(sp[sp.company == c].year.min()) for c in ("Qatar Airways", "Wanda Group")), "2018 2018"),
    ("Gazprom years", " ".join(map(str, sp[sp.company == "Gazprom"].year)), "2018"),
    ("QatarEnergy years", " ".join(map(str, sp[sp.company == "QatarEnergy"].year)), "2022"),
]

# Cross check against the SQL model
con = duckdb.connect(str(ROOT / "data" / "worldcup.duckdb"), read_only=True)
FIGURES += [
    ("SQL: host win rate", con.execute("SELECT win_rate FROM v_host_effect WHERE side = 'Host'").fetchone()[0], 0.627),
    ("SQL: Brazil titles", con.execute("SELECT titles FROM v_titles WHERE team = 'Brazil'").fetchone()[0], 5),
    ("SQL: total goals", con.execute("SELECT SUM(goals) FROM dim_tournament").fetchone()[0], 2548),
    ("SQL: shootouts", con.execute("SELECT SUM(shootouts) FROM dim_tournament").fetchone()[0], 30),
    ("SQL: players in England", con.execute("SELECT players FROM v_squad_leagues WHERE league = 'England'").fetchone()[0], 158),
]

# Goals scored and conceded per match by confederation (A global game, middle chart)
_tm = pd.read_csv(ROOT / "data" / "model" / "team_matches.csv").merge(
    pd.read_csv(ROOT / "data" / "model" / "teams.csv")[["team", "confederation"]], on="team")
_g = _tm.groupby("confederation").agg(m=("match_id", "count"), gf=("goals_for", "sum"), ga=("goals_against", "sum"))
FIGURES += [
    ("CONMEBOL goals scored per match", round(_g.loc["CONMEBOL", "gf"] / _g.loc["CONMEBOL", "m"], 2), 1.62),
    ("CONMEBOL goals conceded per match", round(_g.loc["CONMEBOL", "ga"] / _g.loc["CONMEBOL", "m"], 2), 1.25),
    ("AFC goals scored per match", round(_g.loc["AFC", "gf"] / _g.loc["AFC", "m"], 2), 0.80),
    ("AFC goals conceded per match", round(_g.loc["AFC", "ga"] / _g.loc["AFC", "m"], 2), 2.05),
    ("Confederations scoring more than they concede", sorted(_g.index[_g.gf > _g.ga]), ["CONMEBOL", "UEFA"]),
]

bad = 0
for name, got, want in FIGURES:
    ok = (abs(float(got) - float(want)) < 1e-9) if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    bad += not ok
    print(f"{'OK ' if ok else 'BAD'} {name:<58} {got!s:<30} quoted {want}")
print(f"\n{len(FIGURES)} figures checked, {bad} mismatches")
sys.exit(1 if bad else 0)
