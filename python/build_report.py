"""
Generate the Power BI report (PBIR) for the World Cup PBIP project.
Design: a floodlit pitch at night moves behind every page (a looping GIF in an image visual). Charts sit on dark turf panels,
each with a reading band underneath that opens with the key figure. Pitch green carries the data, trophy gold marks the year shown,
the champions and the figure that matters most, and coral marks the host of the tournament being played. Text is Aptos.
Run after build_semantic_model.py, make_pitch.py and make_worldmap.py; validate with:
    powerbi-report-author validate powerbi/project/WorldCup.Report
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REP = ROOT / "powerbi" / "project" / "WorldCup.Report"
DEFN = REP / "definition"
PAGES = DEFN / "pages"
RES = REP / "StaticResources" / "RegisteredResources"
ASSETS = ROOT / "powerbi" / "assets"
VC_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"

BG = "#06140F"
PANEL, EDGE, NOTE = "#0B2219", "#2B6049", "#11382A"
WHITE, SOFT, MUTED = "#FFFFFF", "#D6EEE2", "#B5D6C5"
PITCH, MINT, DEEP = "#2FA36B", "#7FDDB0", "#1C6B47"
GOLD, CORAL = "#F2C14E", "#FF6B5B"
GRID = "#1F4A37"
CYAN, STEEL, FLAME = MINT, PITCH, GOLD  # names used by the shared helpers below
FONT = "Aptos, 'Segoe UI', sans-serif"
W, H = 1600, 1000
THEME = "FloodlitPitch01.json"
GIF, SKY, MAP = "pitch.gif", "pitch.png", "world_map.png"
DATASET = "FIFA World Cup"
SCOPE = "World Cups 1930 to 2018, international matches 1872 to 2022 and the Qatar 2022 squads"
BALL = "spinning_ball.gif"
TROPHY = "trophy.png"
L = "Team Matches"
PLAY_AXIS = "PBI_CV_16948668_E17D_454B_8664_2F2C470EA8C1"


def lit(v):
    if isinstance(v, bool):
        s = "true" if v else "false"
    elif isinstance(v, int):
        s = f"{v}L"
    elif isinstance(v, float):
        s = f"{v}D"
    else:
        s = "'" + str(v).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": s}}}


def color(hexv):
    return {"solid": {"color": lit(hexv)}}


def props(**kw):
    return [{"properties": dict(kw)}]


def col(entity, prop):
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def mea(entity, prop):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def proj(field, active=False):
    kind = "Column" if "Column" in field else "Measure"
    e, p = field[kind]["Expression"]["SourceRef"]["Entity"], field[kind]["Property"]
    d = {"field": field, "queryRef": f"{e}.{p}", "nativeQueryRef": p}
    if active:
        d["active"] = True
    return d


def resource(name):
    return {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": name}}}


def in_filter(entity, prop, values):
    return {"name": "f", "field": col(entity, prop), "type": "Categorical",
            "filter": {"Version": 2, "From": [{"Name": "d", "Entity": entity, "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}],
                                                        "Values": [[lit(v)["expr"]] for v in values]}}}]}}


def field_fill(entity, measure):
    """Colour each data point from a DAX measure that returns a hex code."""
    return {"properties": {"fill": {"solid": {"color": {"expr": mea(entity, measure)}}}},
            "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}


NO_CHROME = {"title": props(show=lit(False)), "background": props(show=lit(False)), "border": props(show=lit(False)),
             "dropShadow": props(show=lit(False)), "padding": props(top=lit(0.0), bottom=lit(0.0), left=lit(0.0), right=lit(0.0))}
L = "Launches"


class Page:
    def __init__(self, name, display):
        self.id, self.display, self.visuals, self.z, self.nf = name, display, [], 0, 0
        # The moving sky sits under everything else on the page.
        self.add("image", 0, 0, W, H, {
            "objects": {"general": props(imageUrl=resource(GIF)), "imageScaling": props(imageScalingType=lit("Fill"))},
            "visualContainerObjects": NO_CHROME})

    def add(self, vtype, x, y, w, h, visual, name=None):
        self.z += 1000
        vid = name or f"{self.id[:12]}v{len([v for v in self.visuals if v['name'].startswith(self.id[:12])]) + 1:03d}"
        visual["visualType"] = vtype
        self.visuals.append({"$schema": VC_SCHEMA, "name": vid,
                             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
                             "visual": visual})
        return self.visuals[-1]

    def text(self, x, y, w, h, paragraphs, fill=None, pad=(2.0, 2.0, 4.0, 4.0), radius=0.0):
        """paragraphs: list of lists of (text, size, bold, colour)."""
        paras = [{"textRuns": [{"value": t, "textStyle": {"fontSize": f"{s}pt", "fontWeight": "bold" if b else "normal",
                                                          "color": c, "fontFamily": FONT}} for t, s, b, c in runs]}
                 for runs in paragraphs]
        vco = {"background": props(show=lit(False)), "border": props(show=lit(False)), "dropShadow": props(show=lit(False)),
               "padding": props(top=lit(pad[0]), bottom=lit(pad[1]), left=lit(pad[2]), right=lit(pad[3]))}
        if fill:
            vco["background"] = props(show=lit(True), color=color(fill), transparency=lit(8.0))
            vco["border"] = props(show=lit(True), color=color(EDGE), radius=lit(radius), width=lit(1.0))
        return self.add("textbox", x, y, w, h, {"objects": {"general": props(paragraphs=paras)}, "visualContainerObjects": vco})

    def note(self, x, y, w, h, lead, rest, alert=False, size=14):
        """The reading under a chart, opening with the key figure."""
        return self.text(x, y, w, h, [[(lead, size + 1, True, GOLD if alert else MINT), (rest, size, True, WHITE)]],
                         fill=NOTE, pad=(10.0, 8.0, 18.0, 16.0), radius=12.0)

    def chart(self, vtype, x, y, w, h, title, subtitle, query, objects=None, filters=None, sort=None):
        vis = {"query": {"queryState": query},
               "objects": objects or {},
               "visualContainerObjects": {
                   "title": props(show=lit(True), text=lit(title), fontSize=lit(16.0), bold=lit(True), fontColor=color(WHITE),
                                  fontFamily=lit(FONT)),
                   "subTitle": props(show=lit(True), text=lit(subtitle), fontSize=lit(12.0), fontColor=color(MUTED),
                                     fontFamily=lit(FONT)) if subtitle else props(show=lit(False))}}
        if sort:
            vis["query"]["sortDefinition"] = sort
        v = self.add(vtype, x, y, w, h, vis)
        if filters:
            for f in filters:
                self.nf += 1
                f["name"] = f"{self.id[:12]}f{self.nf:03d}"
            v["filterConfig"] = {"filters": filters}
        return v

    def write(self):
        for v in self.visuals:
            embolden(v["visual"])
        d = PAGES / self.id
        if d.exists():
            shutil.rmtree(d)
        (d / "visuals").mkdir(parents=True)
        page = {"$schema": PAGE_SCHEMA, "name": self.id, "displayName": self.display, "displayOption": "FitToPage",
                "height": H, "width": W,
                "objects": {"background": props(image={"image": {"name": lit(SKY), "url": resource(SKY), "scaling": lit("Fit")}},
                                                transparency=lit(0.0)),
                            "outspace": props(color=color(BG))}}
        # The Play Axis must filter the charts, not cross highlight them, so every visual shows only the year being played.
        src = [v["name"] for v in self.visuals if v["visual"]["visualType"].startswith("PBI_CV_")]
        if src:
            page["visualInteractions"] = [{"source": src[0], "target": v["name"], "type": "DataFilter"}
                                          for v in self.visuals if v["visual"]["visualType"] in ("clusteredBarChart", "clusteredColumnChart", "scatterChart")]
        (d / "page.json").write_text(json.dumps(page, indent=2))
        for v in self.visuals:
            (d / "visuals" / v["name"]).mkdir()
            (d / "visuals" / v["name"] / "visual.json").write_text(json.dumps(v, indent=2))


def flag_img(pg, entity, measure, x, y, w, h):
    """The flag of the country a card names, drawn from the Flags table."""
    pg.add("image", x, y, w, h, {"objects": {"image": props(
        sourceType=lit("imageData"), sourceField={"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": measure}}},
        fit=lit("Fit"))}, "visualContainerObjects": NO_CHROME})


def _bump(p, by):
    fs = p.get("fontSize")
    if fs and "Literal" in fs.get("expr", {}):
        val = float(fs["expr"]["Literal"]["Value"].rstrip("D"))
        p["fontSize"] = lit(val + by)


def embolden(vis):
    """Bigger, bold text on every chart and table: axes, legends, data labels, cells, titles and subtitles."""
    obj = vis.get("objects", {})
    for key, by in (("categoryAxis", 2), ("valueAxis", 1), ("legend", 1), ("labels", 1), ("values", 1),
                    ("columnHeaders", 1), ("rowHeaders", 1)):
        for entry in obj.get(key, []):
            p = entry.get("properties", {})
            if "fontSize" in p:
                _bump(p, by)
            p["bold"] = lit(True)
    vco = vis.get("visualContainerObjects", {})
    for entry in vco.get("title", []):
        _bump(entry["properties"], 2)
    for entry in vco.get("subTitle", []):
        if "fontSize" in entry["properties"]:
            _bump(entry["properties"], 1)
            entry["properties"]["bold"] = lit(True)
            entry["properties"]["fontColor"] = color(SOFT)


def icon(pg, name, x, y, s):
    pg.add("image", x, y, s, s, {"objects": {"general": props(imageUrl=resource(f"icon_{name}.png")),
                                             "imageScaling": props(imageScalingType=lit("Fit"))},
                                 "visualContainerObjects": NO_CHROME})


def kpi(pg, x, y, w, h, measure, label, accent=CYAN, entity=L, size=26.0, ico=None):
    """A KPI card with its icon on the right of the card."""
    pg.add("cardVisual", x, y, w, h, {
        "query": {"queryState": {"Data": {"projections": [proj(mea(entity, measure))]}}},
        "objects": {
            "value": [{"properties": {"fontSize": lit(size), "bold": lit(True), "labelDisplayUnits": {"expr": {"Literal": {"Value": "1D"}}},
                                      "fontColor": color(WHITE), "fontFamily": lit(FONT)}, "selector": {"id": "default"}}],
            "label": [{"properties": {"fontSize": lit(13.0), "bold": lit(True), "fontColor": color(SOFT), "textWrap": lit(True),
                                      "fontFamily": lit(FONT)}, "selector": {"id": "default"}},
                      {"properties": {"text": lit(label)}, "selector": {"metadata": f"{entity}.{measure}"}}],
            "accentBar": [{"properties": {"show": lit(True), "color": color(accent), "position": lit("Left"), "width": lit(4)},
                           "selector": {"id": "default"}}],
            "fillCustom": [{"properties": {"show": lit(True), "fillColor": color(PANEL), "transparency": lit(12.0)},
                            "selector": {"id": "default"}}],
            "shapeCustomRectangle": [{"properties": {"tileShape": lit("rectangleRoundedByPixel"), "rectangleRoundedCurve": lit(12)}}]},
        "visualContainerObjects": NO_CHROME})
    if ico:
        sz = min(52, h - 22)
        icon(pg, ico, x + w - sz - 14, y + (h - sz) // 2, sz)


def labels(size=12.0, colour=WHITE):
    return {"labels": props(show=lit(True), fontSize=lit(size), color=color(colour), bold=lit(True), fontFamily=lit(FONT), labelDisplayUnits={"expr": {"Literal": {"Value": "1D"}}})}


def axis_objs(fill=STEEL, value_axis=False, gridlines=False, log=False):
    o = labels(12.0)
    o["dataPoint"] = [{"properties": {"fill": color(fill)}}]
    va = {"show": lit(value_axis), "fontSize": lit(11.0), "labelColor": color(SOFT), "fontFamily": lit(FONT), "gridlineShow": lit(gridlines),
          "gridlineColor": color(GRID)}
    if log:
        va["logAxisScale"] = lit(True)
    o["valueAxis"] = [{"properties": va}]
    o["categoryAxis"] = props(fontSize=lit(12.0), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False))
    return o


def paint(objs, entity, column, mapping):
    for value, c in mapping.items():
        v = f"{value}L" if isinstance(value, int) else "'" + str(value).replace("'", "''") + "'"
        objs["dataPoint"].append({"properties": {"fill": color(c)}, "selector": {"data": [{"scopeId": {"Comparison": {
            "ComparisonKind": 0, "Left": col(entity, column), "Right": {"Literal": {"Value": v}}}}}]}})
    return objs


def cat(entity, column):
    return {"Category": {"projections": [proj(col(entity, column), active=True)]}}


asc = lambda field: {"field": field, "direction": "Ascending"}  # noqa: E731
desc = lambda field: {"field": field, "direction": "Descending"}  # noqa: E731
T, TM, M, I, SQ, G = "Tournaments", "Team Matches", "Matches", "International", "Squads", "Groups"


def header(pg, headline, story):
    """Data set name and scope, the page title and its opening story across the top; author at the bottom right."""
    # The gold trophy stands beside the title on every page
    pg.add("image", 18, 4, 82, 82, {"objects": {"general": props(imageUrl=resource(TROPHY)),
                                              "imageScaling": props(imageScalingType=lit("Fit"))},
                                  "visualContainerObjects": NO_CHROME})
    pg.text(100, 14, 640, 50, [[(DATASET, 26, True, WHITE)]])
    pg.text(100, 58, 660, 30, [[(SCOPE, 12, False, SOFT)]])
    # The spinning football sits at the centre of the header on every page
    pg.add("image", W // 2 - 40, 6, 80, 80, {"objects": {"general": props(imageUrl=resource(BALL)),
                                                       "imageScaling": props(imageScalingType=lit("Fit"))},
                                           "visualContainerObjects": NO_CHROME})
    pg.text(28, 86, W - 56, 40, [[(headline, 19, True, GOLD)]])
    if story:
        pg.text(28, 124, W - 56, 64, [[(story, 13, True, WHITE)]])
    pg.text(W - 520, 962, 492, 30, [[("Prepared by ", 11, False, SOFT), ("Charity Umoh", 11, True, WHITE),
                                     (", Business Analyst, Business Intelligence", 11, False, SOFT)]])


def bars(fill=PITCH, size=11.0, value_axis=False):
    o = axis_objs(fill=fill, value_axis=value_axis)
    o["labels"] = labels(size)["labels"]
    o["valueAxis"][0]["properties"]["gridlineColor"] = color(GRID)
    o["categoryAxis"] = props(fontSize=lit(size), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False))
    return o


def fill_by(objs, entity, measure_name):
    objs["dataPoint"].append(field_fill(entity, measure_name))
    return objs


TOP = 196


def series_colours(objs, entity, column, mapping):
    """Fixed colour per legend value (series) on stacked or clustered charts."""
    for value, c in mapping.items():
        objs.setdefault("dataPoint", []).append({"properties": {"fill": color(c)}, "selector": {"data": [{"scopeId": {"Comparison": {
            "ComparisonKind": 0, "Left": col(entity, column), "Right": {"Literal": {"Value": "'" + value.replace("'", "''") + "'"}}}}}]}})
    return objs


def legend_top(objs):
    objs["legend"] = props(show=lit(True), position=lit("Top"), labelColor=color(WHITE), fontSize=lit(11.0), fontFamily=lit(FONT))
    return objs


def cat_axis(objs, size=10.0):
    objs["categoryAxis"] = props(show=lit(True), fontSize=lit(size), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False),
                                 axisType=lit("Categorical"))
    return objs


def top_n(entity, column, measure_name, n):
    return {"name": "f", "field": col(entity, column), "type": "TopN",
            "filter": {"Version": 2, "From": [{"Name": "subquery", "Expression": {"Subquery": {"Query": {
                "Version": 2, "From": [{"Name": "s", "Entity": entity, "Type": 0}],
                "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": column}, "Name": "field"}],
                "OrderBy": [{"Direction": 2, "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": measure_name}}}],
                "Top": n}}}, "Type": 2}, {"Name": "s", "Entity": entity, "Type": 0}],
                       "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": column}}],
                                                       "Table": {"SourceRef": {"Source": "subquery"}}}}}]}}


def kpi_row(pg, items, y=TOP):
    """Five KPI cards across the page, each with its icon: (measure, label, accent, entity, icon)."""
    for i, (m, lab, acc, e, ico) in enumerate(items):
        kpi(pg, 28 + i * 312, y, 296, 92, m, lab, acc, entity=e, ico=ico)


CONF_COLOURS = {"UEFA": DEEP, "CONMEBOL": GOLD, "CONCACAF": MINT, "CAF": PITCH, "AFC": "#E4F6EC", "OFC": CORAL}

# ================================================================ Page 1  Every tournament (animated)
p1 = Page("tournaments01", "Every tournament")
header(p1, "Brazil won five of the 21 World Cups played from 1930 to 2018",
       "Eight nations shared the 21 titles: Brazil won five, Germany and Italy four each. The tournament grew from 13 teams in 1930 to 32 "
       "from 1998 onward. Goals per match peaked at 5.38 in 1954 and stood at 2.64 in 2018. Press play to watch each tournament in turn.")
LW = 300
p1.add(PLAY_AXIS, 28, TOP, LW, 104, {
    "query": {"queryState": {"category": {"projections": [proj(col("Play Year", "year"), active=True)]}}},
    "objects": {"colorSelector": props(pickedColor=color(GOLD)),
                "captionSettings": props(show=lit(True), captionColor=color(WHITE), fontSize=lit(16.0))},
    "visualContainerObjects": {"background": props(show=lit(True), color=color(PANEL), transparency=lit(10.0)),
                               "border": props(show=lit(True), color=color(EDGE), radius=lit(14.0), width=lit(1.0)),
                               "title": props(show=lit(True), text=lit("Press play: 1930 to 2018"), fontColor=color(GOLD),
                                              fontSize=lit(13.0), bold=lit(True), fontFamily=lit(FONT)),
                               "dropShadow": props(show=lit(False)),
                               "padding": props(top=lit(6.0), bottom=lit(6.0), left=lit(12.0), right=lit(12.0))}},
       name="a7c31e9f0b2d4e6f8a10")
p1.visuals[-1]["visual"]["drillFilterOtherVisuals"] = True
for i, (m, lab, acc, ico) in enumerate([("Year Shown", "Tournament", GOLD, "calendar"), ("Host Shown", "Host", CORAL, "Host Flag Shown"),
                                        ("Winner Shown", "Winner", GOLD, "Winner Flag Shown"), ("Teams Shown", "Teams", PITCH, "shield"),
                                        ("Goals Per Match Shown", "Goals per match", PITCH, "ball")]):
    ky = TOP + 114 + i * 82
    if ico.endswith("Flag Shown"):
        # the country's flag changes with the year being played
        kpi(p1, 28, ky, LW, 74, m, lab, acc, entity=T, size=22.0)
        flag_img(p1, T, ico, 28 + LW - 84, ky + 13, 72, 48)
    else:
        kpi(p1, 28, ky, LW, 74, m, lab, acc, entity=T, ico=ico)
MX, MW, MH = 28 + LW + 16, 820, 440
p1.chart("scatterChart", MX, TOP, MW, MH, "Where the teams come from",
         "Teams sized by matches played to date",
         {**cat("Teams", "label"), "X": {"projections": [proj(mea(TM, "Team Longitude"))]},
          "Y": {"projections": [proj(mea(TM, "Team Latitude"))]}, "Size": {"projections": [proj(mea(TM, "Matches To Date"))]},
          "Tooltips": {"projections": [proj(mea(TM, "Wins To Date")), proj(mea(TM, "Titles To Date"))]}},
         objects={"categoryAxis": props(show=lit(False), showAxisTitle=lit(False), start=lit(-180.0), end=lit(180.0), gridlineShow=lit(False)),
                  "valueAxis": props(show=lit(False), showAxisTitle=lit(False), start=lit(-60.0), end=lit(80.0), gridlineShow=lit(False)),
                  "plotArea": props(image={"image": {"name": lit(MAP), "url": resource(MAP), "scaling": lit("Fit")}}, transparency=lit(0.0)),
                  "bubbles": props(bubbleSize=lit(-10)),
                  "categoryLabels": props(show=lit(False)),
                  "dataPoint": [field_fill(TM, "Team Colour")],
                  "legend": props(show=lit(False))})
p1.add("cardVisual", MX + 8, TOP + 200, 170, 64, {
    "query": {"queryState": {"Data": {"projections": [proj(mea(T, "Year Shown"))]}}},
    "objects": {
        "value": [{"properties": {"fontSize": lit(32.0), "labelDisplayUnits": {"expr": {"Literal": {"Value": "1D"}}}, "bold": lit(True), "fontColor": color(GOLD), "fontFamily": lit(FONT),
                                  "horizontalAlignment": lit("left")}, "selector": {"id": "default"}}],
        "label": [{"properties": {"show": lit(False)}, "selector": {"id": "default"}}],
        "accentBar": [{"properties": {"show": lit(False)}, "selector": {"id": "default"}}],
        "fillCustom": [{"properties": {"show": lit(False)}, "selector": {"id": "default"}}],
        "outline": [{"properties": {"show": lit(False)}, "selector": {"id": "default"}}]},
    "visualContainerObjects": NO_CHROME})
p1.text(MX + 330, TOP + 6, MW - 336, 32,
        [[("● ", 14, True, GOLD), ("Champion to date", 11, True, WHITE),
          ("    ● ", 14, True, CORAL), ("Host that year", 11, True, WHITE),
          ("    ● ", 14, True, MINT), ("Other teams", 11, True, WHITE)]], pad=(2.0, 2.0, 4.0, 4.0))
p1.note(MX, TOP + MH, MW, 72, "Every title went to Europe or South America.",
        " European teams won 12 of the 21 tournaments and South American teams won 9.")
RX = MX + MW + 16
RW = W - 28 - RX
tr = fill_by(bars(size=12.0), TM, "Title Colour")
p1.chart("clusteredBarChart", RX, TOP, RW, 380, "Titles won to date", "Gold marks that year's winner",
         {**cat("Teams", "label"), "Y": {"projections": [proj(mea(TM, "Titles To Date"))]}}, objects=tr,
         filters=[in_filter("Teams", "is_champion", [True])],
         sort={"sort": [desc(mea(TM, "Titles To Date"))], "isDefaultSort": False})
p1.note(RX, TOP + 380, RW, 132, "Brazil has led the count on its own since 1994.",
        " Its fourth title put it ahead of Italy and Germany.")
BY = TOP + 528
gp = fill_by(bars(size=10.0), T, "Year Colour")
gp["categoryAxis"] = props(show=lit(True), fontSize=lit(10.0), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False),
                           axisType=lit("Categorical"), innerPadding=lit(20.0))
p1.chart("clusteredColumnChart", 28, BY, W - 56, 184, "Goals per match at each tournament (gold: the year shown)", None,
         {**cat("Years", "year"), "Y": {"projections": [proj(mea(T, "Goals Per Match"))]}}, objects=gp,
         sort={"sort": [asc(col("Years", "year"))], "isDefaultSort": False})
p1.note(28, BY + 184, W - 56, 50, "Scoring settled after the 1950s.",
        " Since 1962 every tournament averaged between 2.21 (1990) and 2.97 (1970) goals a match.",
        alert=True)

# ================================================================ Page 2  Champions and records
p2 = Page("champions002", "Champions and records")
header(p2, "Brazil won 73 of its 109 World Cup matches, the best record of any team",
       "Brazil and Germany each played 109 matches, more than any other team. Brazil's win rate of 67.0% is the highest among teams with at "
       "least 40 matches. Germany reached eight finals and Brazil seven. Hosts won the title six times, most recently France in 1998.")
kpi_row(p2, [("Tournament Count", "Tournaments", PITCH, T, "calendar"), ("Match Count", "Matches", PITCH, M, "whistle"),
             ("Different Winners", "Different winners", GOLD, T, "cup"), ("Host Champions", "Hosts that won", CORAL, T, "stadium"),
             ("Penalty Finals", "Finals settled on penalties", GOLD, T, "goal")])
CW = 446
C2 = 28 + CW + 16
CY = TOP + 106
CH = 470
wr = fill_by(bars(size=11.0), TM, "Leader Colour")
p2.chart("clusteredBarChart", 28, CY, CW, CH, "Win rate by team", "At least 40 matches; matches played in brackets",
         {**cat("Teams", "record_label"), "Y": {"projections": [proj(mea(TM, "Win Rate"))]}}, objects=wr,
         filters=[in_filter("Teams", "is_regular", [True])], sort={"sort": [desc(mea(TM, "Win Rate"))], "isDefaultSort": False})
p2.note(28, CY + CH, CW, 100, "Mexico won 16 of 57, the lowest rate shown at 28.1%.",
        " Results count after extra time; a shootout counts as a draw.", size=12)
fo = bars(size=11.0)
fo["dataPoint"] = [{"properties": {"fill": color(PITCH)}, "selector": {"metadata": f"{TM}.Finals Reached"}},
                   {"properties": {"fill": color(GOLD)}, "selector": {"metadata": f"{TM}.Titles"}}]
fo["legend"] = props(show=lit(True), position=lit("Top"), labelColor=color(WHITE), fontSize=lit(11.0), fontFamily=lit(FONT))
p2.chart("clusteredBarChart", C2, CY, CW, CH, "Finals reached and titles won", "Every team that reached a final",
         {**cat("Teams", "label"), "Y": {"projections": [{**proj(mea(TM, "Finals Reached")), "displayName": "Finals reached"}, {**proj(mea(TM, "Titles")), "displayName": "Titles won"}]}}, objects=fo,
         filters=[in_filter("Teams", "team", ["Brazil", "Germany", "Italy", "Argentina", "France", "Uruguay", "England", "Spain",
                                              "Netherlands", "Hungary", "Czechoslovakia", "Sweden", "Croatia"])],
         sort={"sort": [desc(mea(TM, "Finals Reached"))], "isDefaultSort": False})
p2.note(C2, CY + CH, CW, 100, "The Netherlands lost all three of its finals,",
        " in 1974, 1978 and 2010. Germany lost four of its eight.", alert=True, size=12)
TX = C2 + CW + 16
TW = W - 28 - TX
p2.chart("tableEx", TX, CY, TW, 500, "Roll of honour", "Every tournament, its host, winner and final result",
         {"Values": {"projections": [
             {**proj(col(T, "year")), "displayName": "Year"}, {**proj(mea(T, "Host Flag")), "displayName": " "},
             {**proj(col(T, "host")), "displayName": "Host"}, {**proj(mea(T, "Winner Flag")), "displayName": "  "},
             {**proj(col(T, "winner")), "displayName": "Winner"}, {**proj(col(T, "final")), "displayName": "Final"}]}},
         objects={"values": props(fontColorPrimary=color(WHITE), backColorPrimary=color(PANEL), fontColorSecondary=color(WHITE),
                                  backColorSecondary=color(NOTE), fontSize=lit(10.0), fontFamily=lit(FONT)),
                  "columnHeaders": props(fontColor=color(GOLD), backColor=color(PANEL), fontSize=lit(11.0), bold=lit(True), fontFamily=lit(FONT)),
                  "total": props(totals=lit(False)),
                  "grid": props(gridHorizontal=lit(False), gridVertical=lit(False), rowPadding=lit(0), imageHeight=lit(11.0), imageWidth=lit(17.0)),
                  "columnWidth": [{"properties": {"value": lit(24.0)}, "selector": {"metadata": f"{T}.Host Flag"}},
                                  {"properties": {"value": lit(24.0)}, "selector": {"metadata": f"{T}.Winner Flag"}}]},
         sort={"sort": [desc(col(T, "year"))], "isDefaultSort": False})
p2.note(TX, CY + 500, TW, 70, "Six hosts won at home:",
        " Uruguay 1930, Italy 1934, England 1966, Germany 1974, Argentina 1978 and France 1998.", size=12)

# ================================================================ Page 3  How matches are won
p3 = Page("matcheswon03", "How matches are won")
header(p3, "Six in ten World Cup matches were drawn or decided by a single goal",
       "Of the 900 matches from 1930 to 2018, 199 ended level and 357 were won by one goal. 1:0 is the most common score. Knockout football "
       "has tightened: since 1998 knockout matches average fewer goals than group matches, and one in three goes past 90 minutes.")
kpi_row(p3, [("Total Goals", "Goals scored", GOLD, M, "ball"), ("Most Common Score", "Most common score", GOLD, M, "whistle"),
             ("Close Match Share", "Drawn or won by one goal", PITCH, M, "equals"), ("Scoreless Draws", "Matches ending 0:0", PITCH, M, "goal"),
             ("Biggest Margin", "Biggest winning margin", CORAL, M, "flag")])
CY, CH, NH3 = TOP + 106, 290, 112
sc = cat_axis(fill_by(bars(size=11.0), M, "Score Colour"), 12.0)
p3.chart("clusteredColumnChart", 28, CY, 500, CH, "The most common scores", "Ten most common scores, winner first",
         {**cat(M, "scoreline"), "Y": {"projections": [proj(mea(M, "Match Count"))]}}, objects=sc,
         filters=[top_n(M, "scoreline", "Match Count", 10)], sort={"sort": [desc(mea(M, "Match Count"))], "isDefaultSort": False})
p3.note(28, CY + CH, 500, NH3, "1:0 was the most common score, in 172 of 900 matches.",
        " 2:1 followed with 141 and 2:0 with 99.", alert=True)
mg = cat_axis(fill_by(bars(size=11.0), M, "Margin Colour"), 11.0)
p3.chart("clusteredColumnChart", 544, CY, 480, CH, "Winning margin", "Matches by goal difference after extra time",
         {**cat("Margins", "margin_band"), "Y": {"projections": [proj(mea(M, "Match Count"))]}}, objects=mg,
         sort={"sort": [asc(col("Margins", "margin_band"))], "isDefaultSort": False})
p3.note(544, CY + CH, 480, NH3, "556 matches, 61.8%, were drawn or won by one goal.",
        " Only 37 were won by five or more. Nine goals is the record margin, reached three times.")
p3.chart("tableEx", 1040, CY, 532, CH, "Penalty shootout records", "Teams with two or more World Cup shootouts",
         {"Values": {"projections": [{**proj(col("Teams", "label")), "displayName": "Team"},
                                     {**proj(mea(TM, "Shootouts Played")), "displayName": "Shootouts"},
                                     {**proj(mea(TM, "Shootouts Won")), "displayName": "Won"}]}},
         objects={"values": props(fontColorPrimary=color(WHITE), backColorPrimary=color(PANEL), fontColorSecondary=color(WHITE),
                                  backColorSecondary=color(NOTE), fontSize=lit(10.0), fontFamily=lit(FONT)),
                  "columnHeaders": props(fontColor=color(GOLD), backColor=color(PANEL), fontSize=lit(10.0), bold=lit(True), fontFamily=lit(FONT)),
                  "total": props(totals=lit(False)),
                  "grid": props(gridHorizontal=lit(False), gridVertical=lit(False), rowPadding=lit(0))},
         filters=[in_filter("Teams", "team", ["Argentina", "Germany", "Brazil", "France", "England", "Spain", "Italy", "Netherlands",
                                              "Croatia", "Republic of Ireland", "Russia", "Costa Rica", "Mexico", "Romania"])],
         sort={"sort": [desc(mea(TM, "Shootouts Played")), desc(mea(TM, "Shootouts Won"))], "isDefaultSort": False})
p3.note(1040, CY + CH, 532, NH3, "Germany won all four of its shootouts and Argentina four of five.",
        " England, Spain and Italy each won one of four; Mexico and Romania lost both of theirs.")
DY = CY + CH + NH3 + 16
ph = bars(size=10.0, value_axis=True)
ph.pop("labels")
ph["dataPoint"] = [{"properties": {"fill": color(PITCH)}, "selector": {"metadata": f"{M}.Group Goals Per Match"}},
                   {"properties": {"fill": color(GOLD)}, "selector": {"metadata": f"{M}.Knockout Goals Per Match"}}]
ph["lineStyles"] = props(strokeWidth=lit(3))
ph["valueAxis"][0]["properties"]["gridlineShow"] = lit(True)
legend_top(cat_axis(ph))
p3.chart("lineChart", 28, DY, W - 56, 150, "Goals per match: group stage (green) against knockout ties (gold)", None,
         {**cat("Years", "year"), "Y": {"projections": [{**proj(mea(M, "Group Goals Per Match")), "displayName": "Group stage"},
                                                        {**proj(mea(M, "Knockout Goals Per Match")), "displayName": "Knockout"}]}}, objects=ph,
         sort={"sort": [asc(col("Years", "year"))], "isDefaultSort": False})
p3.note(28, DY + 150, W - 56, 62, "Knockout ties used to be the high scoring ones.",
        " Up to 1994 they averaged 3.73 goals against 2.80 in groups. Since 1998 they average 2.42 against 2.54.", alert=True)

# ================================================================ Page 4  Home advantage
p4 = Page("homeadvant03", "Home advantage")
header(p4, "Hosts won 62.7% of their World Cup matches; all other teams won 37.3%",
       "Hosts won 74 of their 118 World Cup matches and six titles. The edge has narrowed: since 2002 hosts have won 16 of 33 matches. "
       "Close matches also grew: 62 World Cup matches went beyond 90 minutes and 30 were settled on penalties, all since 1982.")
kpi_row(p4, [("Host Win Rate", "Host win rate", GOLD, TM, "house"), ("Other Win Rate", "Other teams' win rate", PITCH, TM, "shield"),
             ("Draw Share", "Matches drawn", PITCH, M, "equals"), ("Past 90 Minutes", "Went beyond 90 minutes", PITCH, M, "stopwatch"),
             ("Shootouts", "Penalty shootouts", CORAL, M, "goal")])
SW = 370
CY = TOP + 106
hs = fill_by(bars(size=13.0), TM, "Side Colour")
p4.chart("clusteredColumnChart", 28, CY, 300, 300, "World Cup win rate", "Hosts against all other teams",
         {**cat(TM, "side"), "Y": {"projections": [proj(mea(TM, "Win Rate"))]}}, objects=hs)
p4.note(28, CY + 300, 300, 108, "Hosts won 74 of 118.",
        " Since 2002 they have won 16 of 33, or 48.5%.", alert=True)
hy = cat_axis(fill_by(bars(size=9.0), TM, "Host Era Colour"), 9.0)
p4.chart("clusteredColumnChart", 344, CY, 600, 300, "Host win rate by tournament", "Gold marks 2002 onward",
         {**cat("Years", "year"), "Y": {"projections": [proj(mea(TM, "Host Win Rate By Year"))]}}, objects=hy,
         sort={"sort": [asc(col("Years", "year"))], "isDefaultSort": False})
p4.note(344, CY + 300, 600, 108, "Hosts won every match in 1930.",
        " Hosts won only one match in 1938, 1982, 1994 and 2010.")
DX = 960
DW = W - 28 - DX
st = bars(size=10.0)
st.pop("labels")
st["dataPoint"] = [{"properties": {"fill": color(PITCH)}, "selector": {"metadata": f"{M}.Extra Time Only"}},
                   {"properties": {"fill": color(CORAL)}, "selector": {"metadata": f"{M}.Shootouts"}}]
st["categoryAxis"] = props(show=lit(True), fontSize=lit(10.0), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False),
                           axisType=lit("Categorical"))
st["legend"] = props(show=lit(True), position=lit("Top"), labelColor=color(WHITE), fontSize=lit(11.0), fontFamily=lit(FONT))
st["valueAxis"][0]["properties"]["show"] = lit(True)
st["valueAxis"][0]["properties"]["gridlineShow"] = lit(True)
p4.chart("columnChart", DX, CY, DW, 300, "Matches that went beyond 90 minutes",
         "Decided in extra time or by golden goal, and settled on penalties, by tournament",
         {**cat("Years", "year"), "Y": {"projections": [{**proj(mea(M, "Extra Time Only")), "displayName": "Extra time"},
                                                       {**proj(mea(M, "Shootouts")), "displayName": "Penalties"}]}}, objects=st,
         sort={"sort": [asc(col("Years", "year"))], "isDefaultSort": False})
p4.note(DX, CY + 300, DW, 108, "1990 and 2014 each had eight matches go past 90 minutes,",
        " four of them settled on penalties. The first World Cup shootout came in 1982, after penalties were introduced for knockout ties.")
DY = CY + 422
dr = bars(size=10.0, value_axis=True)
dr.pop("labels")
dr["dataPoint"] = [{"properties": {"fill": color(GOLD)}}]
dr["lineStyles"] = props(strokeWidth=lit(3))
dr["categoryAxis"] = props(show=lit(True), fontSize=lit(10.0), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False),
                           axisType=lit("Categorical"))
dr["valueAxis"][0]["properties"]["gridlineShow"] = lit(True)
p4.chart("lineChart", 28, DY, W - 56, 172, "Matches drawn or settled on penalties", None,
         {**cat("Years", "year"), "Y": {"projections": [proj(mea(M, "Draw Share"))]}}, objects=dr,
         sort={"sort": [asc(col("Years", "year"))], "isDefaultSort": False})
p4.note(28, DY + 172, W - 56, 50, "No match was drawn in 1930; the peak was 32.7% in 1982.",
        " In 2014 and 2018 one match in five ended level (20.3%). Across all 900 matches, 22.1% were draws.")

# ================================================================ Page 5  A global game
p5 = Page("globalgame05", "A global game")
header(p5, "Europe and South America won every title, but the rest of the world now fills about two in five places",
       "UEFA teams made 246 of the 457 team appearances from 1930 to 2018, 53.8%, and CONMEBOL teams 85. Since 1998 teams from Africa, Asia "
       "and North and Central America have filled 12 to 14 of the 32 places each time. Teams are grouped by their current confederation.")
kpi_row(p5, [("Confederation Count", "Confederations represented", PITCH, TM, "globe"),
             ("UEFA Appearance Share", "UEFA share of team places", PITCH, TM, "shield"),
             ("CONMEBOL Win Rate", "CONMEBOL win rate", GOLD, TM, "cup"),
             ("Outside Top Four", "Top four places outside UEFA and CONMEBOL", CORAL, TM, "flag"),
             ("Africa Asia 2018", "African and Asian teams, 2018", PITCH, TM, "players")])
CY, CH = TOP + 106, 222
st = legend_top(cat_axis(bars(size=10.0)))
st.pop("labels")
series_colours(st, "Confederations", "confederation", CONF_COLOURS)
st["valueAxis"][0]["properties"]["show"] = lit(True)
st["valueAxis"][0]["properties"]["gridlineShow"] = lit(True)
p5.chart("columnChart", 28, CY, 980, CH, "Teams at each tournament by confederation", None,
         {**cat("Years", "year"), "Series": {"projections": [proj(col("Confederations", "confederation"))]},
          "Y": {"projections": [proj(mea(TM, "Teams Taking Part"))]}}, objects=st,
         sort={"sort": [asc(col("Years", "year"))], "isDefaultSort": False})
p5.note(28, CY + CH, 980, 80, "African and Asian teams went from at most one each to ten between them in 2018.",
        " Since 1998 every tournament has had at least four from each.")
cw = paint(bars(size=11.0), "Confederations", "label", {"CONMEBOL (South America)": GOLD})
p5.chart("clusteredBarChart", 1024, CY, 548, CH, "Share of World Cup matches won", None,
         {**cat("Confederations", "label"), "Y": {"projections": [proj(mea(TM, "Win Rate"))]}}, objects=cw,
         sort={"sort": [desc(mea(TM, "Win Rate"))], "isDefaultSort": False})
p5.note(1024, CY + CH, 548, 80, "CONMEBOL teams won 48.6% of matches, UEFA 43.4%.",
        " Africa won 20.4% and Asia 15.6%.", alert=True)
RY = CY + CH + 96
p5.chart("tableEx", 28, RY, 470, 258, "Titles, finals and top four", None,
         {"Values": {"projections": [{**proj(col("Confederations", "label")), "displayName": "Confederation"},
                                     {**proj(mea(TM, "Titles")), "displayName": "Titles"},
                                     {**proj(mea(TM, "Finals Reached")), "displayName": "Finals"},
                                     {**proj(mea(TM, "Top Four Places")), "displayName": "Top four"}]}},
         objects={"values": props(fontColorPrimary=color(WHITE), backColorPrimary=color(PANEL), fontColorSecondary=color(WHITE),
                                  backColorSecondary=color(NOTE), fontSize=lit(11.0), fontFamily=lit(FONT)),
                  "columnHeaders": props(fontColor=color(GOLD), backColor=color(PANEL), fontSize=lit(11.0), bold=lit(True), fontFamily=lit(FONT)),
                  "total": props(totals=lit(False)),
                  "grid": props(gridHorizontal=lit(False), gridVertical=lit(False), rowPadding=lit(2))},
         filters=[in_filter("Confederations", "confederation", ["UEFA", "CONMEBOL", "CONCACAF", "AFC"])],
         sort={"sort": [desc(mea(TM, "Top Four Places"))], "isDefaultSort": False})
p5.note(28, RY + 258, 470, 76, "Only two top four places went elsewhere:",
        " the United States in 1930 and South Korea in 2002.")
gs = legend_top(bars(size=11.0))
gs["dataPoint"] = [{"properties": {"fill": color(PITCH)}, "selector": {"metadata": f"{TM}.Goals For Per Match"}},
                   {"properties": {"fill": color(CORAL)}, "selector": {"metadata": f"{TM}.Goals Against Per Match"}}]
p5.chart("clusteredBarChart", 514, RY, 592, 258, "Goals scored and conceded per match", None,
         {**cat("Confederations", "confederation"), "Y": {"projections": [{**proj(mea(TM, "Goals For Per Match")), "displayName": "Scored"},
                                                                          {**proj(mea(TM, "Goals Against Per Match")), "displayName": "Conceded"}]}},
         objects=gs, filters=[in_filter("Confederations", "confederation", ["UEFA", "CONMEBOL", "CONCACAF", "CAF", "AFC"])],
         sort={"sort": [desc(mea(TM, "Goals For Per Match"))], "isDefaultSort": False})
p5.note(514, RY + 258, 592, 76, "Only Europe and South America score more than they concede.",
        " Asian teams score 0.80 a match and concede 2.05.", alert=True)
p5.chart("tableEx", 1122, RY, 450, 258, "Teams that have played", None,
         {"Values": {"projections": [{**proj(col("Confederations", "label")), "displayName": "Confederation"},
                                     {**proj(mea(TM, "Teams Taking Part")), "displayName": "Teams"}]}},
         objects={"values": props(fontColorPrimary=color(WHITE), backColorPrimary=color(PANEL), fontColorSecondary=color(WHITE),
                                  backColorSecondary=color(NOTE), fontSize=lit(10.0), fontFamily=lit(FONT)),
                  "columnHeaders": props(fontColor=color(GOLD), backColor=color(PANEL), fontSize=lit(10.0), bold=lit(True), fontFamily=lit(FONT)),
                  "total": props(totals=lit(False)),
                  "grid": props(gridHorizontal=lit(False), gridVertical=lit(False), rowPadding=lit(0))},
         sort={"sort": [desc(mea(TM, "Teams Taking Part"))], "isDefaultSort": False})
p5.note(1122, RY + 258, 450, 76, "36 UEFA teams have played,",
        " against 9 from CONMEBOL.")

# ================================================================ Page 6  International football
p6 = Page("international6", "International football")
header(p6, "Home sides have won about half their home internationals in every era since 1872",
       "The 17,769 international matches cover 90 competitions, and 44.3% are friendlies. Scoring fell from 4.28 goals per match before 1920 "
       "to between 2.53 and 2.69 since 1970, yet the home side's win rate at home has stayed between 49.2% and 52.0% in every era.")
kpi_row(p6, [("International Matches", "International matches", PITCH, I, "calendar"),
             ("Competition Count", "Competitions", PITCH, I, "cup"),
             ("Friendly Share", "Friendlies", PITCH, I, "handshake"),
             ("International Goals Per Match", "Goals per match", GOLD, I, "ball"),
             ("Home Win At Home", "Home side win rate at home", GOLD, I, "house")])
CY, CH = TOP + 106, 262
ge = cat_axis(fill_by(bars(size=11.0), I, "Era Colour"), 10.0)
p6.chart("clusteredColumnChart", 28, CY, 500, CH, "Goals per match by era", None,
         {**cat(I, "era"), "Y": {"projections": [proj(mea(I, "International Goals Per Match"))]}}, objects=ge,
         sort={"sort": [asc(col(I, "era"))], "isDefaultSort": False})
p6.note(28, CY + CH, 500, 112, "Goals per match fell from 4.28 before 1920 to 2.53 in 1970 to 1989.",
        " It has stayed between 2.53 and 2.69 since 1970.", alert=True)
hv = legend_top(cat_axis(bars(size=9.0), 10.0))
hv["dataPoint"] = [{"properties": {"fill": color(GOLD)}, "selector": {"metadata": f"{I}.Home Win At Home"}},
                   {"properties": {"fill": color(PITCH)}, "selector": {"metadata": f"{I}.Home Win Neutral"}}]
p6.chart("clusteredColumnChart", 544, CY, 540, CH, "First named team's win rate by era", None,
         {**cat(I, "era"), "Y": {"projections": [{**proj(mea(I, "Home Win At Home")), "displayName": "Playing at home"},
                                                 {**proj(mea(I, "Home Win Neutral")), "displayName": "Neutral venue"}]}}, objects=hv,
         sort={"sort": [asc(col(I, "era"))], "isDefaultSort": False})
p6.note(544, CY + CH, 540, 112, "Home sides won between 49.2% and 52.0% at home in every era.",
        " At neutral venues the first named team won 41.7% overall, about 8 points less.")
tv = cat_axis(fill_by(bars(size=13.0), I, "Type Colour"), 12.0)
p6.chart("clusteredColumnChart", 1100, CY, 472, CH, "Home side win rate at home", "Competitive matches against friendlies",
         {**cat(I, "match_type"), "Y": {"projections": [proj(mea(I, "Home Win At Home"))]}}, objects=tv)
p6.note(1100, CY + CH, 472, 112, "Home advantage is stronger when the match counts.",
        " Home sides won 51.8% of competitive matches at home and 48.0% of friendlies.")
RY = CY + CH + 128
cm = paint(bars(size=11.0), I, "tournament", {"Friendly": GOLD})
p6.chart("clusteredBarChart", 28, RY, 760, 212, "The five largest competitions", None,
         {**cat(I, "tournament"), "Y": {"projections": [proj(mea(I, "International Matches"))]}}, objects=cm,
         filters=[top_n(I, "tournament", "International Matches", 5)], sort={"sort": [desc(mea(I, "International Matches"))], "isDefaultSort": False})
em = cat_axis(bars(size=11.0), 10.0)
p6.chart("clusteredColumnChart", 804, RY, 768, 212, "Matches played by era", None,
         {**cat(I, "era"), "Y": {"projections": [proj(mea(I, "International Matches"))]}}, objects=em,
         sort={"sort": [asc(col(I, "era"))], "isDefaultSort": False})
p6.note(28, RY + 212, 760, 56, "Friendlies make up 7,871 of the 17,769 matches.",
        " World Cup qualifiers follow with 3,541.", size=12)
p6.note(804, RY + 212, 768, 56, "The busiest era was 1990 to 2009, with 6,083 matches.",
        " 2010 to 2022 already has 3,977.", size=12)

# ================================================================ Page 7  Qatar 2022 squads
p7 = Page("qatarsquad04", "Qatar 2022 squads")
header(p7, "158 of the 831 players named for Qatar 2022 played their club football in England",
       "The squad lists cover all 32 teams. Two in three players, 550 of 831, played for clubs outside their own country. Ghana named the "
       "youngest squad at an average age of 24.7 and Iran the oldest at 28.9. The data was compiled before the tournament, so it holds "
       "the squads and FIFA rankings but not the 2022 results.")
kpi_row(p7, [("Squad Teams", "Teams", PITCH, SQ, "shield"), ("Players", "Players", PITCH, SQ, "players"),
             ("Average Age", "Average age", PITCH, SQ, "calendar"), ("Abroad Share", "Playing abroad", GOLD, SQ, "plane"),
             ("Most Caps", "Most caps (Cristiano Ronaldo)", GOLD, SQ, "boot")])
CY = TOP + 106
LW4 = 370
lg = fill_by(bars(size=12.0), SQ, "League Colour")
p7.chart("clusteredBarChart", 28, CY, LW4, 520, "Where the players play", "Players by club league country, top 12",
         {**cat(SQ, "league"), "Y": {"projections": [proj(mea(SQ, "Players"))]}}, objects=lg,
         filters=[{"name": "f", "field": col(SQ, "league"), "type": "TopN",
                   "filter": {"Version": 2, "From": [{"Name": "subquery", "Expression": {"Subquery": {"Query": {
                       "Version": 2, "From": [{"Name": "s", "Entity": SQ, "Type": 0}],
                       "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": "league"}, "Name": "field"}],
                       "OrderBy": [{"Direction": 2, "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": "Players"}}}],
                       "Top": 12}}}, "Type": 2}, {"Name": "s", "Entity": SQ, "Type": 0}],
                              "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "s"}}, "Property": "league"}}],
                                                              "Table": {"SourceRef": {"Source": "subquery"}}}}}]}}],
         sort={"sort": [desc(mea(SQ, "Players"))], "isDefaultSort": False})
p7.note(28, CY + 520, LW4, 112, "Five European leagues held 453 players, 54.5%.",
        " Every Qatar and Saudi Arabia player played at home.", alert=True)
KX = 28 + LW4 + 16
cl = fill_by(bars(size=11.0), SQ, "Club Colour")
p7.chart("clusteredBarChart", KX, CY, 370, 520, "Clubs with the most players", "Top 10 clubs",
         {**cat(SQ, "club"), "Y": {"projections": [proj(mea(SQ, "Players"))]}}, objects=cl,
         filters=[top_n(SQ, "club", "Players", 10)], sort={"sort": [desc(mea(SQ, "Players"))], "isDefaultSort": False})
p7.note(KX, CY + 520, 370, 112, "Bayern Munich supplied 17 players, the most of any club.",
        " Manchester City and Barcelona sent 16 each.")
AX = KX + 370 + 16
AW = 370
ag = fill_by(bars(size=11.0), SQ, "Age Colour")
ag["valueAxis"][0]["properties"]["start"] = lit(20.0)
ag["categoryAxis"] = props(fontSize=lit(11.0), labelColor=color(WHITE), fontFamily=lit(FONT), gridlineShow=lit(False))
p7.chart("clusteredBarChart", AX, CY, AW, 520, "Average squad age", "Seven youngest and seven oldest squads",
         {**cat(G, "team"), "Y": {"projections": [proj(mea(SQ, "Average Age"))]}}, objects=ag,
         filters=[in_filter(G, "team", ["Ghana", "United States", "Ecuador", "Spain", "Senegal", "Cameroon", "Morocco",
                                        "Belgium", "Uruguay", "Brazil", "Argentina", "Tunisia", "Mexico", "Iran"])],
         sort={"sort": [asc(mea(SQ, "Average Age"))], "isDefaultSort": False})
p7.note(AX, CY + 520, AW, 112, "Ghana averaged 24.7 years, Iran 28.9.",
        " Spain, ranked seventh, had the fourth youngest squad at 25.7.")
GX = AX + AW + 16
GW = W - 28 - GX
p7.chart("tableEx", GX, CY, GW, 520, "Groups and FIFA rankings", "FIFA rank and players based at home",
         {"Values": {"projections": [
             {**proj(col(G, "group_name")), "displayName": "Group"}, {**proj(col(G, "team")), "displayName": "Team"},
             {**proj(col(G, "fifa_ranking")), "displayName": "FIFA rank"}, {**proj(col(G, "home_based")), "displayName": "Home based"}]}},
         objects={"values": props(fontColorPrimary=color(WHITE), backColorPrimary=color(PANEL), fontColorSecondary=color(WHITE),
                                  backColorSecondary=color(NOTE), fontSize=lit(10.0), fontFamily=lit(FONT)),
                  "columnHeaders": props(fontColor=color(GOLD), backColor=color(PANEL), fontSize=lit(11.0), bold=lit(True), fontFamily=lit(FONT)),
                  "grid": props(gridHorizontal=lit(False), gridVertical=lit(False), rowPadding=lit(1))},
         sort={"sort": [asc(col(G, "group_name")), asc(col(G, "fifa_ranking"))], "isDefaultSort": False})
p7.note(GX, CY + 520, GW, 112, "Brazil entered ranked first,",
        " with 3 of its 26 players based in Brazil. Argentina, ranked third, had 1.")

# ================================================================ Page 8  Partners and sponsors (researched)
p8 = Page("sponsors0008", "Partners and sponsors")
header(p8, "Six brands backed every World Cup from 2010 to 2022, while Chinese companies grew from one deal to four",
       "FIFA's top commercial tier, the FIFA Partners, kept adidas, Coca-Cola, Hyundai Kia and Visa through all four tournaments, and Budweiser "
       "and McDonald's sponsored all four. Gulf and Chinese companies took a growing share: 6 of the 14 deals in 2022, against 2 of 14 in 2010.")
kpi_row(p8, [("Deals 2022", "Commercial deals, Qatar 2022", PITCH, "Sponsors", "handshake"),
             ("Partners 2022", "FIFA Partners, Qatar 2022", GOLD, "Sponsors", "cup"),
             ("Brands In All Four", "Brands at all four tournaments", GOLD, "Sponsors", "calendar"),
             ("Chinese Companies 2022", "Chinese companies, Qatar 2022", CORAL, "Sponsors", "globe"),
             ("Brands Total", "Brands across 2010 to 2022", PITCH, "Sponsors", "chart")])
CY = TOP + 106
SPN = "Sponsors"
mx = {"values": [{"properties": {"fontSize": lit(11.0), "fontFamily": lit(FONT), "bold": lit(True),
                                 "backColorPrimary": color(PANEL), "backColorSecondary": color(PANEL),
                                 "fontColorPrimary": color(WHITE), "fontColorSecondary": color(WHITE)}},
                 {"properties": {"backColor": {"solid": {"color": {"expr": mea(SPN, "Tier Fill")}}},
                                 "fontColor": {"solid": {"color": {"expr": mea(SPN, "Tier Font")}}}},
                  "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{SPN}.Tier Mark"}}],
      "columnHeaders": props(fontColor=color(GOLD), backColor=color(PANEL), fontSize=lit(12.0), bold=lit(True), fontFamily=lit(FONT)),
      "rowHeaders": props(fontColor=color(WHITE), backColor=color(PANEL), fontSize=lit(11.0), bold=lit(True), fontFamily=lit(FONT)),
      "grid": props(gridHorizontal=lit(True), gridHorizontalColor=color(NOTE), gridVertical=lit(True), gridVerticalColor=color(NOTE),
                    rowPadding=lit(2)),
      "subTotals": props(rowSubtotals=lit(False), columnSubtotals=lit(False))}
p8.chart("pivotTable", 28, CY, 640, 640, "Who backed each tournament", "Gold: FIFA Partner. Green: FIFA World Cup Sponsor",
         {"Rows": {"projections": [{**proj(col(SPN, "company"), active=True), "displayName": "Company"}]},
          "Columns": {"projections": [{**proj(col(SPN, "year"), active=True), "displayName": "World Cup"}]},
          "Values": {"projections": [{**proj(mea(SPN, "Tier Mark")), "displayName": "Tier"}]}}, objects=mx,
         sort={"sort": [asc(col(SPN, "company"))], "isDefaultSort": False})
RX = 684
RW = W - 28 - RX
REGION_COLOURS = {"China": GOLD, "Middle East": CORAL, "Europe": DEEP, "North America": PITCH, "Asia outside China": MINT,
                  "Africa": "#A8E6C6", "South America": "#D6EEE2"}
rg = legend_top(cat_axis(bars(size=10.0), 12.0))
rg.pop("labels")
series_colours(rg, SPN, "home_region", REGION_COLOURS)
rg["valueAxis"][0]["properties"]["show"] = lit(True)
rg["valueAxis"][0]["properties"]["gridlineShow"] = lit(True)
p8.chart("columnChart", RX, CY, RW, 300, "Deals by where the company is based", "Both tiers, by tournament",
         {**cat(SPN, "year"), "Series": {"projections": [proj(col(SPN, "home_region"))]},
          "Y": {"projections": [proj(mea(SPN, "Deals"))]}}, objects=rg,
         sort={"sort": [asc(col(SPN, "year"))], "isDefaultSort": False})
p8.note(RX, CY + 300, RW, 86, "Chinese companies went from one deal to four.",
        " Yingli Solar was the only one in 2010 and 2014. Wanda Group, Hisense, Mengniu and Vivo backed both 2018 and 2022.", alert=True)
p8.note(RX, CY + 402, RW, 112, "The FIFA Partner tier changed as the hosts changed.",
        " Emirates and Sony left after 2014. Qatar Airways and Wanda Group joined for 2018, Gazprom backed Russia 2018 only, "
        "and QatarEnergy joined for Qatar 2022.")
p8.text(RX, CY + 530, RW, 110, [[("Source note: ", 12, True, GOLD),
                                 ("These lists are researched from FIFA media releases and trade press (Sportcal, Statista, ISPO and Inside "
                                  "World Football). They are not part of the match data. Regional supporters are not included.", 12, True, WHITE)]],
        fill=PANEL, pad=(10.0, 8.0, 16.0, 14.0), radius=12.0)

# ================================================================ Page 9  Findings
p9 = Page("findings0005", "Findings")
header(p9, "What the record says, and what it suggests", None)
kpi_row(p9, [("Brazil Titles", "Brazil's titles", GOLD, TM, "cup"), ("Host Win Rate", "Host win rate", GOLD, TM, "house"),
             ("Close Match Share", "Drawn or won by one goal", PITCH, M, "equals"), ("Shootouts", "Penalty shootouts", CORAL, M, "goal"),
             ("Abroad Share", "2022 players based abroad", PITCH, SQ, "plane")], y=140)
rows = [
    ("Hosts won 62.7% of their matches and six titles, but only 16 of 33 matches since 2002.",
     "Give the host some home advantage when forecasting a tournament, weighted to recent tournaments rather than the full history."),
    ("Six in ten matches were drawn or won by one goal, and since 1998 one knockout match in three goes past 90 minutes.",
     "Include extra time and penalty records when assessing knockout matches. Germany won all four of its shootouts; England won one of four."),
    ("Europe and South America won all 21 titles, while Africa and Asia went from at most one team each to ten in 2018.",
     "Judge teams from outside Europe and South America on their current squads and recent results, not on title history."),
    ("Home sides have won between 49.2% and 52.0% of home internationals in every era since 1872.",
     "Treat home advantage as a stable factor when rating international results. It is larger in competitive matches than friendlies."),
    ("550 of the 831 players at Qatar 2022 played for clubs abroad, 158 of them in England.",
     "Follow club league form alongside national team results when scouting a squad."),
    ("Gulf and Chinese companies held 6 of the 14 commercial deals in 2022, against 2 of 14 in 2010.",
     "Expect companies from the host country to join the top tier, as Gazprom did for Russia 2018 and QatarEnergy for Qatar 2022."),
]
FX, FW = 28, 700
AX, AW = FX + FW + 16, W - 28 - (FX + FW + 16)
p9.text(FX, 244, FW, 34, [[("Finding", 15, True, GOLD)]])
p9.text(AX, 244, AW, 34, [[("What it suggests", 15, True, MINT)]])
y = 278
for shows, act in rows:
    p9.text(FX, y, FW, 80, [[(shows, 14, True, WHITE)]], fill=PANEL, pad=(10.0, 8.0, 16.0, 14.0), radius=14.0)
    p9.text(AX, y, AW, 80, [[(act, 14, True, WHITE)]], fill=NOTE, pad=(10.0, 8.0, 16.0, 14.0), radius=14.0)
    y += 90
p9.text(28, y + 4, W - 56, 128, [[("How I built it", 15, True, GOLD)],
                                 [("I used Python to give each team one name across the files (Germany FR became Germany, USA became United "
                                   "States), split the joint 2002 host, reshaped every match into one row per team and mapped teams to "
                                   "coordinates and confederations. I modelled the data in SQL with quality checks, loaded it into Power BI with "
                                   "Power Query, wrote the measures in DAX and checked every figure on these pages against the source files with "
                                   "Python. The partner and sponsor lists come from FIFA and trade press.", 13, True, WHITE)]], fill=PANEL, pad=(14.0, 10.0, 18.0, 16.0), radius=14.0)

# ================================================================ Theme, report.json, pages.json
PAGES.mkdir(parents=True, exist_ok=True)
for old in PAGES.iterdir():
    if old.is_dir():
        shutil.rmtree(old)
ALL = (p1, p2, p3, p4, p5, p6, p7, p8, p9)
for pg in ALL:
    pg.write()
(PAGES / "pages.json").write_text(json.dumps({
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
    "pageOrder": [p.id for p in ALL], "activePageName": p1.id}, indent=2))
if RES.exists():
    shutil.rmtree(RES)
RES.mkdir(parents=True)
theme = {
    "name": THEME,
    "dataColors": [PITCH, GOLD, MINT, CORAL, DEEP, "#A8E6C6"],
    "background": PANEL, "foreground": WHITE, "tableAccent": GOLD,
    "textClasses": {"label": {"fontFace": FONT, "color": WHITE, "fontSize": 12},
                    "title": {"fontFace": FONT, "color": WHITE, "fontSize": 16},
                    "callout": {"fontFace": FONT, "color": WHITE, "fontSize": 24}},
    "visualStyles": {"*": {"*": {
        "background": [{"show": True, "color": {"solid": {"color": PANEL}}, "transparency": 10}],
        "border": [{"show": True, "color": {"solid": {"color": EDGE}}, "radius": 14, "width": 1}],
        "dropShadow": [{"show": False}],
        "visualHeader": [{"show": False}],
        "padding": [{"top": 12, "bottom": 8, "left": 14, "right": 14}],
        "valueAxis": [{"gridlineColor": {"solid": {"color": GRID}}, "labelColor": {"solid": {"color": SOFT}}}],
        "categoryAxis": [{"labelColor": {"solid": {"color": WHITE}}}]}}},
}
(RES / THEME).write_text(json.dumps(theme, indent=2))
for f in (GIF, SKY, MAP, BALL, TROPHY):
    shutil.copy(ASSETS / f, RES / f)
ICONS = sorted(p.stem for p in (ASSETS / "icons").glob("*.png"))
for n in ICONS:
    shutil.copy(ASSETS / "icons" / f"{n}.png", RES / f"icon_{n}.png")
rep = json.loads((DEFN / "report.json").read_text())
rep["themeCollection"]["customTheme"] = {"name": THEME, "reportVersionAtImport": rep["themeCollection"]["baseTheme"]["reportVersionAtImport"],
                                         "type": "RegisteredResources"}
rep["publicCustomVisuals"] = [PLAY_AXIS]
rep["resourcePackages"] = [p for p in rep["resourcePackages"] if p["name"] != "RegisteredResources"] + [{
    "name": "RegisteredResources", "type": "RegisteredResources",
    "items": [{"name": THEME, "path": THEME, "type": "CustomTheme"}, {"name": GIF, "path": GIF, "type": "Image"},
              {"name": MAP, "path": MAP, "type": "Image"}, {"name": SKY, "path": SKY, "type": "Image"},
              {"name": BALL, "path": BALL, "type": "Image"}, {"name": TROPHY, "path": TROPHY, "type": "Image"}] + [{"name": f"icon_{n}.png", "path": f"icon_{n}.png", "type": "Image"} for n in ICONS]}]
(DEFN / "report.json").write_text(json.dumps(rep, indent=2))
print("report written:", len(ALL), "pages,", sum(len(p.visuals) for p in ALL), "visuals")
