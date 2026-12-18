"""Write the Power BI semantic model (TMDL) for the World Cup PBIP project.
Power Query loads the model tables prepared by build_model.py; DAX measures carry every figure on the report."""
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SM = ROOT / "powerbi" / "project" / "WorldCup.SemanticModel"
DEF = SM / "definition"
(DEF / "tables").mkdir(parents=True, exist_ok=True)
DATA_FOLDER = r"C:\Users\BUSINESS-ANALSYT\Downloads\CY DATA\World cup\Dashboard\data\model" + "\\"
_rng = __import__("random").Random(1930)
u = lambda: str(uuid.UUID(int=_rng.getrandbits(128), version=4))  # noqa: E731
exec(open(Path(__file__).with_name("tmdl_helpers.py")).read())


def csv_m(file, types):
    t = ", ".join(f'{{"{c}", {ty}}}' for c, ty in types)
    return f"""
let
    Source = Csv.Document(File.Contents(DataFolder & "{file}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {{{t}}}, "en-US")
in
    Typed
"""


N, I, T, L, DT = "type number", "Int64.Type", "type text", "type logical", "type date"
s, i, d, b, dt = "string", "int64", "double", "boolean", "dateTime"
TABLES = {
    "Tournaments": ("tournaments.csv", [("year", I, i, "0"), ("host", T, s, None), ("winner", T, s, None), ("runner_up", T, s, None),
                                        ("third", T, s, None), ("fourth", T, s, None), ("teams", I, i, "0"), ("matches", I, i, "0"),
                                        ("goals", I, i, "#,0"), ("draws", I, i, "0"), ("past_90", I, i, "0"), ("shootouts", I, i, "0"),
                                        ("host_won", I, i, "0"), ("final", T, s, None), ("label", T, s, None)]),
    "Teams": ("teams.csv", [("team", T, s, None), ("label", T, s, None), ("lat", N, d, "0.00"), ("lon", N, d, "0.00"),
                            ("matches", I, i, "0"), ("wins", I, i, "0"), ("goals", I, i, "0"), ("tournaments", I, i, "0"),
                            ("titles", I, i, "0"), ("finals", I, i, "0"), ("is_champion", L, b, None), ("is_regular", L, b, None),
                            ("record_label", T, s, None), ("confederation", T, s, None)]),
    "Years": ("years.csv", [("year", I, i, "0")]),
    "Play Year": ("years.csv", [("year", I, i, "0")]),
    "Matches": ("matches.csv", [("match_id", I, i, "0"), ("year", I, i, "0"), ("date", DT, dt, "dd mmm yyyy"), ("stage", T, s, None),
                                ("home_team", T, s, None), ("home_goals", I, i, "0"), ("away_goals", I, i, "0"), ("away_team", T, s, None),
                                ("decided_by", T, s, None), ("host_at_home", L, b, None), ("goals", I, i, "0"), ("is_draw", I, i, "0"),
                                ("phase", T, s, None), ("scoreline", T, s, None), ("margin", I, i, "0"), ("margin_band", T, s, None),
                                ("result_text", T, s, None)]),
    "Team Matches": ("team_matches.csv", [("match_id", I, i, "0"), ("year", I, i, "0"), ("stage", T, s, None), ("team", T, s, None),
                                          ("opponent", T, s, None), ("goals_for", I, i, "0"), ("goals_against", I, i, "0"),
                                          ("result", T, s, None), ("is_win", I, i, "0"), ("shootout_win", I, i, "0"),
                                          ("in_shootout", I, i, "0"), ("is_host", I, i, "0"), ("side", T, s, None)]),
    "Placings": ("placings.csv", [("year", I, i, "0"), ("team", T, s, None), ("place", I, i, "0")]),
    "Hosts": ("hosts.csv", [("year", I, i, "0"), ("team", T, s, None)]),
    "Decided": ("decided.csv", [("decided_by", T, s, None), ("decided_order", I, i, "0")]),
    "International": ("international.csv", [("match_id", I, i, "0"), ("date", DT, dt, "dd mmm yyyy"), ("year", I, i, "0"),
                                            ("decade", T, s, None), ("tournament", T, s, None), ("home_team", T, s, None),
                                            ("home_goals", I, i, "0"), ("away_goals", I, i, "0"), ("away_team", T, s, None),
                                            ("venue", T, s, None), ("home_result", T, s, None), ("home_win", I, i, "0"),
                                            ("is_friendly", I, i, "0"), ("goals", I, i, "0"), ("era", T, s, None),
                                            ("era_order", I, i, "0"), ("match_type", T, s, None)]),
    "Squads": ("squads.csv", [("player_id", I, i, "0"), ("team", T, s, None), ("position", T, s, None), ("player", T, s, None),
                              ("captain", I, i, "0"), ("age", I, i, "0"), ("caps", I, i, "0"), ("goals", I, i, "0"),
                              ("wc_goals", I, i, "0"), ("league", T, s, None), ("club", T, s, None)]),
    "Margins": ("margins.csv", [("margin_band", T, s, None), ("band_order", I, i, "0")]),
    "Confederations": ("confederations.csv", [("confederation", T, s, None), ("region", T, s, None), ("conf_order", I, i, "0"),
                                              ("label", T, s, None)]),
    "Sponsors": ("sponsors.csv", [("year", I, i, "0"), ("company", T, s, None), ("tier", T, s, None), ("hq_country", T, s, None),
                                  ("home_region", T, s, None), ("tier_mark", T, s, None), ("company_order", I, i, "0"),
                                  ("tournaments_backed", I, i, "0")]),
    "Flags": ("flags.csv", [("country", T, s, None), ("flag", T, s, None)]),
    "Groups": ("groups_2022.csv", [("group_name", T, s, None), ("team", T, s, None), ("fifa_ranking", I, i, "0"), ("players", I, i, "0"),
                                   ("avg_age", N, d, "0.0"), ("avg_caps", N, d, "0.0"), ("home_based", I, i, "0"), ("label", T, s, None)]),
}
SORT = {("Decided", "decided_by"): "decided_order", ("Margins", "margin_band"): "band_order",
        ("Confederations", "confederation"): "conf_order", ("Confederations", "label"): "conf_order",
        ("International", "era"): "era_order", ("Sponsors", "company"): "company_order"}
HIDDEN = {"decided_order", "match_id", "player_id", "band_order", "conf_order", "era_order", "company_order"}
Y = "VAR y = [Year Shown]\n"


def img(m):
    """Mark a measure as an image URL so Power BI draws the flag instead of the text."""
    return m.replace("\t\tdisplayFolder:", "\t\tdataCategory: ImageUrl\n\t\tdisplayFolder:", 1)
MEASURES = {
    "Tournaments": [
        measure("Year Shown", "SELECTEDVALUE ( 'Play Year'[year], 2018 )", "0", "Timeline"),
        measure("Host Shown", Y + "RETURN CALCULATE ( MAX ( Tournaments[host] ), Tournaments[year] = y )", None, "Timeline"),
        measure("Winner Shown", Y + "RETURN CALCULATE ( MAX ( Tournaments[winner] ), Tournaments[year] = y )", None, "Timeline"),
        img(measure("Host Flag Shown", "LOOKUPVALUE ( Flags[flag], Flags[country], [Host Shown] )", None, "Flags")),
        img(measure("Winner Flag Shown", "LOOKUPVALUE ( Flags[flag], Flags[country], [Winner Shown] )", None, "Flags")),
        img(measure("Host Flag", "IF ( HASONEVALUE ( Tournaments[year] ), LOOKUPVALUE ( Flags[flag], Flags[country], MAX ( Tournaments[host] ) ) )", None, "Flags")),
        img(measure("Winner Flag", "IF ( HASONEVALUE ( Tournaments[year] ), LOOKUPVALUE ( Flags[flag], Flags[country], MAX ( Tournaments[winner] ) ) )", None, "Flags")),
        measure("Teams Shown", Y + "RETURN CALCULATE ( MAX ( Tournaments[teams] ), Tournaments[year] = y )", "0", "Timeline"),
        measure("Goals Per Match Shown", Y + "RETURN CALCULATE ( [Goals Per Match], Tournaments[year] = y )", "0.00", "Timeline"),
        measure("Tournament Shown", "[Year Shown] & \"  \" & [Host Shown]", None, "Timeline"),
        measure("Tournament Count", "COUNTROWS ( Tournaments )", "0", "Tournaments"),
        measure("Goals Per Match", "DIVIDE ( SUM ( Tournaments[goals] ), SUM ( Tournaments[matches] ) )", "0.00", "Tournaments"),
        measure("Host Champions", "SUM ( Tournaments[host_won] )", "0", "Tournaments"),
        measure("Different Winners", "DISTINCTCOUNT ( Tournaments[winner] )", "0", "Tournaments"),
        measure("Penalty Finals", "CALCULATE ( COUNTROWS ( Matches ), Matches[stage] = \"Final\", Matches[decided_by] = \"Penalties\" )", "0", "Tournaments"),
        measure("Year Colour", "IF ( MAX ( Years[year] ) = [Year Shown], \"#F2C14E\", \"#2FA36B\" )", None, "Timeline"),
    ],
    "Team Matches": [
        measure("Team Match Count", "COUNTROWS ( 'Team Matches' )", "#,0", "Teams"),
        measure("Wins", "SUM ( 'Team Matches'[is_win] )", "#,0", "Teams"),
        measure("Win Rate", "DIVIDE ( [Wins], [Team Match Count] )", "0.0%", "Teams"),
        measure("Goals For Per Match", "DIVIDE ( SUM ( 'Team Matches'[goals_for] ), [Team Match Count] )", "0.00", "Teams"),
        measure("Goals Against Per Match", "DIVIDE ( SUM ( 'Team Matches'[goals_against] ), [Team Match Count] )", "0.00", "Teams"),
        measure("Matches To Date", Y + "RETURN CALCULATE ( [Team Match Count], Years[year] <= y )", "#,0", "Map"),
        measure("Wins To Date", Y + "RETURN CALCULATE ( [Wins], Years[year] <= y )", "#,0", "Map"),
        measure("Titles To Date", Y + "RETURN CALCULATE ( COUNTROWS ( Placings ), Placings[place] = 1, Years[year] <= y ) + 0", "0", "Map"),
        measure("Team Longitude", "IF ( [Matches To Date] > 0, MAX ( Teams[lon] ) )", "0.00", "Map"),
        measure("Team Latitude", "IF ( [Matches To Date] > 0, MAX ( Teams[lat] ) )", "0.00", "Map"),
        measure("Team Colour", Y + "VAR isHost = CALCULATE ( COUNTROWS ( Hosts ), Years[year] = y ) > 0\n"
                "RETURN SWITCH ( TRUE (), isHost, \"#FF6B5B\", [Titles To Date] > 0, \"#F2C14E\", \"#7FDDB0\" )", None, "Map"),
        measure("Title Colour", Y + "RETURN IF ( CALCULATE ( COUNTROWS ( Placings ), Placings[place] = 1, Years[year] = y ) > 0, \"#F2C14E\", \"#2FA36B\" )",
                None, "Map"),
        measure("Host Win Rate", "CALCULATE ( [Win Rate], REMOVEFILTERS ( 'Team Matches' ), 'Team Matches'[is_host] = 1 )", "0.0%", "Host"),
        measure("Other Win Rate", "CALCULATE ( [Win Rate], REMOVEFILTERS ( 'Team Matches' ), 'Team Matches'[is_host] = 0 )", "0.0%", "Host"),
        measure("Host Win Rate By Year", "CALCULATE ( [Win Rate], 'Team Matches'[is_host] = 1 )", "0%", "Host"),
        measure("Host Era Colour", "IF ( MAX ( Years[year] ) >= 2002, \"#F2C14E\", \"#2FA36B\" )", None, "Host"),
        measure("Side Colour", "IF ( MAX ( 'Team Matches'[side] ) = \"Host\", \"#F2C14E\", \"#2FA36B\" )", None, "Host"),
        measure("Titles", "CALCULATE ( COUNTROWS ( Placings ), Placings[place] = 1 ) + 0", "0", "Teams"),
        measure("Top Four Places", "COUNTROWS ( Placings ) + 0", "0", "Teams"),
        measure("Shootouts Played", "SUM ( 'Team Matches'[in_shootout] )", "0", "Teams"),
        measure("Shootouts Won", "SUM ( 'Team Matches'[shootout_win] )", "0", "Teams"),
        measure("Teams Taking Part", "DISTINCTCOUNT ( 'Team Matches'[team] )", "0", "Confederations"),
        measure("Team Appearances", "SUMX ( VALUES ( Years[year] ), CALCULATE ( DISTINCTCOUNT ( 'Team Matches'[team] ) ) )", "#,0", "Confederations"),
        measure("UEFA Appearance Share", "DIVIDE ( CALCULATE ( [Team Appearances], REMOVEFILTERS (), Teams[confederation] = \"UEFA\" ), CALCULATE ( [Team Appearances], REMOVEFILTERS () ) )", "0.0%", "Confederations"),
        measure("CONMEBOL Win Rate", "CALCULATE ( [Win Rate], REMOVEFILTERS (), Teams[confederation] = \"CONMEBOL\" )", "0.0%", "Confederations"),
        measure("Confederation Count", "CALCULATE ( DISTINCTCOUNT ( Teams[confederation] ), REMOVEFILTERS () )", "0", "Confederations"),
        measure("Outside Top Four", "CALCULATE ( COUNTROWS ( Placings ), REMOVEFILTERS (), NOT Teams[confederation] IN { \"UEFA\", \"CONMEBOL\" } )", "0", "Confederations"),
        measure("Africa Asia 2018", "CALCULATE ( DISTINCTCOUNT ( 'Team Matches'[team] ), REMOVEFILTERS (), Years[year] = 2018, Teams[confederation] IN { \"CAF\", \"AFC\" } )", "0", "Confederations"),
        measure("Conf Colour", "IF ( MAX ( Teams[confederation] ) = \"CONMEBOL\", \"#F2C14E\", \"#2FA36B\" )", None, "Confederations"),
        measure("Finals Reached", "CALCULATE ( COUNTROWS ( Placings ), Placings[place] <= 2 ) + 0", "0", "Teams"),
        measure("Brazil Titles", "CALCULATE ( [Titles], REMOVEFILTERS (), Placings[team] = \"Brazil\" )", "0", "Teams"),
        measure("Leader Colour", "IF ( MAX ( Teams[team] ) = \"Brazil\", \"#F2C14E\", \"#2FA36B\" )", None, "Teams"),
    ],
    "Matches": [
        measure("Match Count", "COUNTROWS ( Matches )", "#,0", "Matches"),
        measure("Total Goals", "SUM ( Matches[goals] )", "#,0", "Matches"),
        measure("All Goals Per Match", "DIVIDE ( [Total Goals], [Match Count] )", "0.00", "Matches"),
        measure("Draw Share", "DIVIDE ( SUM ( Matches[is_draw] ), [Match Count] )", "0.0%", "Matches"),
        measure("Past 90 Minutes", "CALCULATE ( [Match Count], Matches[decided_by] <> \"Normal time\" )", "0", "Matches"),
        measure("Shootouts", "CALCULATE ( [Match Count], Matches[decided_by] = \"Penalties\" )", "0", "Matches"),
        measure("Group Goals Per Match", "CALCULATE ( [All Goals Per Match], Matches[phase] = \"Group\" )", "0.00", "Matches"),
        measure("Knockout Goals Per Match", "CALCULATE ( [All Goals Per Match], Matches[phase] = \"Knockout\" )", "0.00", "Matches"),
        measure("Close Match Share", "DIVIDE ( CALCULATE ( [Match Count], Matches[margin] <= 1 ), [Match Count] )", "0.0%", "Matches"),
        measure("Scoreless Draws", "CALCULATE ( [Match Count], Matches[goals] = 0 )", "0", "Matches"),
        measure("Most Common Score", "FIRSTNONBLANK ( TOPN ( 1, VALUES ( Matches[scoreline] ), [Match Count] ), 1 )", None, "Matches"),
        measure("Biggest Margin", "CALCULATE ( MAX ( Matches[margin] ), REMOVEFILTERS () )", '0" goals"', "Matches"),
        measure("Score Colour", "IF ( MAX ( Matches[scoreline] ) = \"1:0\", \"#F2C14E\", \"#2FA36B\" )", None, "Matches"),
        measure("Margin Colour", "IF ( MAX ( Margins[band_order] ) <= 2, \"#F2C14E\", \"#2FA36B\" )", None, "Matches"),
        measure("Extra Time Only", "CALCULATE ( [Match Count], Matches[decided_by] IN { \"Extra time\", \"Golden goal\" } )", "0", "Matches"),
    ],
    "International": [
        measure("International Matches", "COUNTROWS ( International )", "#,0", "International"),
        measure("Home Win Rate", "AVERAGE ( International[home_win] )", "0.0%", "International"),
        measure("International Goals Per Match", "AVERAGE ( International[goals] )", "0.00", "International"),
        measure("Home Win At Home", "CALCULATE ( [Home Win Rate], International[venue] = \"Home team at home\" )", "0.0%", "International"),
        measure("Home Win Neutral", "CALCULATE ( [Home Win Rate], International[venue] = \"Neutral venue\" )", "0.0%", "International"),
        measure("Friendly Share", "DIVIDE ( CALCULATE ( [International Matches], International[is_friendly] = 1 ), [International Matches] )", "0.0%", "International"),
        measure("Competition Count", "DISTINCTCOUNT ( International[tournament] )", "0", "International"),
        measure("Era Colour", "IF ( MAX ( International[era_order] ) <= 2, \"#F2C14E\", \"#2FA36B\" )", None, "International"),
        measure("Type Colour", "IF ( MAX ( International[match_type] ) = \"Competitive\", \"#F2C14E\", \"#2FA36B\" )", None, "International"),
        measure("Venue Colour", "IF ( MAX ( International[venue] ) = \"Home team at home\", \"#F2C14E\", \"#2FA36B\" )", None, "International"),
    ],
    "Squads": [
        measure("Players", "COUNTROWS ( Squads )", "#,0", "Squads"),
        measure("Average Age", "AVERAGE ( Squads[age] )", "0.0", "Squads"),
        measure("Players Abroad", "CALCULATE ( [Players], FILTER ( Squads, Squads[league] <> Squads[team] ) )", "#,0", "Squads"),
        measure("Abroad Share", "DIVIDE ( [Players Abroad], [Players] )", "0.0%", "Squads"),
        measure("Most Caps", "MAX ( Squads[caps] )", "0", "Squads"),
        measure("Squad Teams", "DISTINCTCOUNT ( Squads[team] )", "0", "Squads"),
        measure("Club Colour", "IF ( MAX ( Squads[club] ) = \"Bayern Munich\", \"#F2C14E\", \"#2FA36B\" )", None, "Squads"),
        measure("League Colour", "IF ( MAX ( Squads[league] ) = \"England\", \"#F2C14E\", \"#2FA36B\" )", None, "Squads"),
        measure("Age Colour", "IF ( MAX ( Groups[team] ) IN { \"Ghana\", \"Iran\" }, \"#F2C14E\", \"#2FA36B\" )", None, "Squads"),
    ],
    "Sponsors": [
        measure("Deals", "COUNTROWS ( Sponsors )", "0", "Sponsors"),
        measure("Tier Mark", "IF ( HASONEVALUE ( Sponsors[company] ), MAX ( Sponsors[tier_mark] ) )", None, "Sponsors"),
        measure("Tier Fill", "SWITCH ( [Tier Mark], \"Partner\", \"#F2C14E\", \"Sponsor\", \"#2FA36B\", \"#0B2219\" )", None, "Sponsors"),
        measure("Tier Font", "IF ( [Tier Mark] = \"Partner\", \"#0B2219\", \"#FFFFFF\" )", None, "Sponsors"),
        measure("Deals 2022", "CALCULATE ( [Deals], REMOVEFILTERS (), Sponsors[year] = 2022 )", "0", "Sponsors"),
        measure("Partners 2022", "CALCULATE ( [Deals], REMOVEFILTERS (), Sponsors[year] = 2022, Sponsors[tier] = \"FIFA Partner\" )", "0", "Sponsors"),
        measure("Brands In All Four", "CALCULATE ( DISTINCTCOUNT ( Sponsors[company] ), REMOVEFILTERS (), Sponsors[tournaments_backed] = 4 )", "0", "Sponsors"),
        measure("Chinese Companies 2022", "CALCULATE ( [Deals], REMOVEFILTERS (), Sponsors[year] = 2022, Sponsors[home_region] = \"China\" )", "0", "Sponsors"),
        measure("Brands Total", "CALCULATE ( DISTINCTCOUNT ( Sponsors[company] ), REMOVEFILTERS () )", "0", "Sponsors"),
    ],
}
for name, (file, cols_) in TABLES.items():
    cdefs = [col(c, dtp, fmt, summarize="none", sort_by=SORT.get((name, c)), hidden=c in HIDDEN) for c, _, dtp, fmt in cols_]
    if name == "Flags":
        cdefs = [d.replace("\t\tlineageTag:", "\t\tdataCategory: ImageUrl\n\t\tlineageTag:", 1) if d.startswith("\tcolumn flag") else d
                 for d in cdefs]
    table(name, cdefs, csv_m(file, [(c, ty) for c, ty, _, _ in cols_]), MEASURES.get(name, []))

REL = [("Tournaments.year", "Years.year"), ("'Team Matches'.year", "Years.year"), ("'Team Matches'.team", "Teams.team"),
       ("Placings.year", "Years.year"), ("Placings.team", "Teams.team"), ("Hosts.year", "Years.year"), ("Hosts.team", "Teams.team"),
       ("Matches.year", "Years.year"), ("Matches.decided_by", "Decided.decided_by"), ("Squads.team", "Groups.team"),
       ("Matches.margin_band", "Margins.margin_band"), ("Teams.confederation", "Confederations.confederation")]
(DEF / "relationships.tmdl").write_text("".join(f"relationship {u()}\n\tfromColumn: {a}\n\ttoColumn: {b_}\n\n" for a, b_ in REL))
(DEF / "expressions.tmdl").write_text(
    f'expression DataFolder = "{DATA_FOLDER}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n'
    f"\tlineageTag: {u()}\n\n\tannotation PBI_ResultType = Text\n")
repr_t = lambda t: f"'{t}'" if ' ' in t else t  # noqa: E731
order = ",".join(f'"{t}"' for t in ["DataFolder", *TABLES])
refs = "".join(f"ref table {repr_t(t)}\n" for t in TABLES)
(DEF / "model.tmdl").write_text(
    "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n"
    "\tdiscourageImplicitMeasures\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
    f"\tannotation __PBI_TimeIntelligenceEnabled = 0\n\n\tannotation PBI_QueryOrder = [{order}]\n\n" + refs)
(DEF / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n")
(SM / "definition.pbism").write_text('{\n  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",\n  "version": "4.2",\n  "settings": {}\n}\n')
(SM / ".platform").write_text('{\n  "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",\n'
                              '  "metadata": {\n    "type": "SemanticModel",\n    "displayName": "WorldCup"\n  },\n'
                              f'  "config": {{\n    "version": "2.0",\n    "logicalId": "{u()}"\n  }}\n}}\n')
print("semantic model written:", len(TABLES), "tables,", sum(len(v) for v in MEASURES.values()), "measures")
