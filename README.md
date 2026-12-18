# FIFA World Cup Analysis

## Project Overview

The objective of this project is to analyse every FIFA World Cup from the first tournament in Uruguay in 1930 to Russia 2018, alongside 17,769 international matches played from 1872 to 2022, the squads named for Qatar 2022 and the companies that paid to back the tournament. I wanted to answer six things: who wins the World Cup and how the title count built up, how matches are won, how much playing at home helps, how the tournament spread beyond Europe and South America, how international football has changed since 1872, and which companies back the tournament.

The data covers 21 tournaments, 900 World Cup matches, 81 teams and 2,548 goals.

![FIFA World Cup report playing from 1930 to 2018](images/world_cup_playback.gif)

The animation above is the first page of the Power BI report playing tournament by tournament. The cards, the team map, the title race and the goals chart all move together as each World Cup is played.

![Every tournament](images/every_tournament.png)

## Scope of the Project

### Data Collection

The data comes in seven CSV files:

1. World cups: one row per tournament with the host, the top four, goals, teams and matches played.
2. World Cup matches: every match from 1930 to 2018 with the stage, the score and whether it went to extra time or penalties.
3. International matches: 17,769 matches from 1872 to 2022, including friendlies and qualifiers, with whether the home team played in its own country.
4. Qatar 2022 groups, squads and fixtures: the 32 teams with their FIFA rankings and the 831 players named.
5. A data dictionary describing every field.

I added one researched file, `data/research/sponsors.csv`: the FIFA Partners and FIFA World Cup Sponsors for 2010, 2014, 2018 and 2022, with each company's home country. It is not part of the match data, and its sources are listed at the end of this README.

### Tools and Technologies

Data Source: seven CSV files

ETL Tools: Power Query, SQL (DuckDB) and Python for data preparation

Data Modelling: a team match table (Team Matches) and a match table (Matches) linked to tournaments (Tournaments), teams with map coordinates (Teams), years (Years), top four placings (Placings), hosts (Hosts) and how each match was decided (Decided); international matches (International); and the Qatar 2022 squads (Squads) linked to groups and rankings (Groups). A separate Play Year table drives the tournament by tournament playback.

Visualization Tool: Power BI project (PBIP), with the Play Axis visual from AppSource for the playback

### Data Cleaning and Transformation

1. Gave every team one name across the files. Germany FR became Germany, USA became United States, Korea Republic became South Korea and Soviet Union became Russia, matching the match file. West Germany results are recorded as Germany in the source, and Soviet Union results as Russia, so the report labels that team Soviet Union and Russia.
2. Split the joint 2002 host, Korea/Japan, into its two teams so both count as hosts.
3. Reshaped every World Cup match into one row per team, giving 1,800 team results with goals for, goals against, win, draw or loss, and whether the team was the host.
4. Read how each match was decided from the win conditions text: normal time, extra time, golden goal or penalties, and which team won the shootout.
5. Added approximate map coordinates for all 81 teams so they can be placed on a world map.
6. Built each tournament's final result as text, and noted that 1950 had no final because a final round group decided it.
7. For the 2022 squads, removed the captain marker from player names, flagged captains, and compared each player's club league with his country to count players based abroad.
8. Ran twelve data quality checks that must pass before the report is built, including match and goal totals agreeing with the tournament file, two team rows for every match, coordinates and a confederation for every team, one winner per tournament and per shootout, and no duplicate international match IDs.
9. Added each team's current confederation (UEFA, CONMEBOL, CONCACAF, CAF, AFC or OFC), split matches into group stage and knockout ties (the 1934 and 1938 "First round" were knockouts, and the 1950 final round was a group), and added the score winner first (for example 2:1) and the winning margin.
10. Grouped the international matches into six eras, and into competitive matches and friendlies.
11. Flagged for the reader: 2022 is listed without results because the data was compiled before the tournament, 10 tournament rows needed name fixes, 30 matches were settled on penalties, and the last international match is dated 27 September 2022.

### Analysis Areas

How did the title count build up, tournament by tournament?

Which teams have the best World Cup record, and who reaches finals?

How are World Cup matches won: which scores and margins are most common, and how have knockout ties changed?

How much does playing at home help, at the World Cup and in international football?

How has the World Cup spread across the six confederations, and how do they compare?

How has international football changed from 1872 to 2022?

Where did the Qatar 2022 players play their club football, and how old were the squads?

Which companies backed the World Cup from 2010 to 2022, and where are they based?

### Key Metrics

Titles and finals reached, by team and up to each tournament

Matches, wins and win rate by team

Goals per match by tournament

Host win rate compared with other teams

Home win rate in international football, at home and at neutral venues

Matches beyond 90 minutes, penalty shootouts and share of matches drawn

Most common scores, winning margins and penalty shootout records

Teams, win rate and top four places by confederation

International goals per match and home win rate by era

Players by club league and by club, average squad age and share of players based abroad

FIFA Partners and World Cup Sponsors by tournament and by home region

### Power BI Features I Used

Power Query: one DataFolder parameter loads the sixteen model tables, so the report refreshes from any computer.

Data Modelling: Team Matches, Placings, Hosts, Tournaments and Matches link to Years, and the team tables link to Teams. Play Year stands alone, so the tournament being played can show titles, wins and matches up to that year without filtering the underlying results.

DAX: 91 measures, including titles won to date, matches and wins to date, the host and winner of the year shown, the team colour on the map (gold for champions to date, coral for the host that year), host and other team win rates, goals scored and conceded per match, draw share and players based abroad. Flag measures look up each host and winner in a Flags table whose images are marked as image URLs, so the flags change with the year being played.

Animation: the Play Axis visual plays the tournaments from 1930 to 2018 and filters every visual on the page. The team map is a scatter chart drawn over a world map image, with each team placed by its latitude and longitude and sized by matches played to date. The title race bar chart reorders itself as each title is won.

Report Design: nine pages on a moving floodlit pitch, which is an animated image of a pitch at night with sweeping floodlights, with a gold trophy beside the title and a spinning football at the centre of every header. Every KPI card carries its own icon, the Host and Winner cards show the country's flag, and the roll of honour has a flag beside every host and winner. The trophy, icons and flags are all drawn in code for this report. Charts sit on dark turf panels, pitch green carries the data, trophy gold marks the year shown and the leaders, and coral marks hosts and penalties. Each visual has its insight written in a band underneath it.

To open the report: open `powerbi/project/WorldCup.pbip` in Power BI Desktop, set the DataFolder parameter to this repository's `data/model/` folder, then click Refresh. Press play at the top left of the first page to run the tournaments.

## Insights

1. Eight nations have won all 21 World Cups. Brazil won five, Germany and Italy four each, Argentina, France and Uruguay two each, and England and Spain one each.
2. Every title went to Europe (12) or South America (9).
3. Brazil has led the title count on its own since its fourth title in 1994. Italy reached four titles in 2006 and Germany in 2014.
4. Goals per match peaked at 5.38 in 1954. Since 1962 every tournament has averaged between 2.21 (1990) and 2.97 (1970), and across all 900 matches the average is 2.83.

![Champions and records](images/champions_and_records.png)

5. Brazil and Germany each played 109 matches, more than any other team. Brazil won 73, a win rate of 67.0%, the best of the 13 teams with at least 40 matches.
6. Germany reached eight finals and Brazil seven. The Netherlands reached three, in 1974, 1978 and 2010, and lost all three.
7. Hosts won the title six times: Uruguay 1930, Italy 1934, England 1966, Germany 1974, Argentina 1978 and France 1998.

![How matches are won](images/how_matches_are_won.png)

8. Six in ten matches (556 of 900, 61.8%) were drawn or won by one goal. 1:0 is the most common score with 172 matches, then 2:1 with 141 and 2:0 with 99. Only 37 matches were won by five goals or more, and the biggest margin, nine goals, came three times.
9. Knockout ties used to be the high scoring matches: from 1930 to 1994 they averaged 3.73 goals against 2.80 in the group stage. Since 1998 they average 2.42 against 2.54, and one knockout match in three goes past 90 minutes.
10. Germany won all four of its penalty shootouts and Argentina four of five. England, Spain and Italy each won one of four, and Mexico and Romania lost both of theirs.

![Home advantage](images/home_advantage.png)

11. Hosts won 74 of their 118 World Cup matches, 62.7%, against 37.3% for all other teams. Since 2002 the edge has narrowed: hosts won 16 of 33, or 48.5%.
12. Hosts won every match in 1930, but only one match in 1938, 1982, 1994 and 2010.
13. 62 World Cup matches went beyond 90 minutes and 30 were settled on penalties, all since 1982. 1990 and 2014 each had eight matches go past 90 minutes.
14. No match was drawn in 1930. The share of draws peaked at 32.7% in 1982 and was 20.3% in both 2014 and 2018.

![A global game](images/a_global_game.png)

15. UEFA teams made 246 of the 457 team appearances, 53.8%, and CONMEBOL teams 85. Since 1998 teams from Africa, Asia and North and Central America have filled 12 to 14 of the 32 places each time.
16. Until 1978 no tournament had more than one African and one Asian team. Since 1998 there have been at least four from each, and ten between them in 2018.
17. CONMEBOL teams won 48.6% of their matches and UEFA teams 43.4%, against 20.4% for African teams and 15.6% for Asian teams. Only two top four places have gone outside the two: the United States (third, 1930) and South Korea (fourth, 2002).
18. Only European and South American teams score more goals than they concede. CONMEBOL teams score 1.62 a match and concede 1.25; Asian teams score 0.80 and concede 2.05.

![International football](images/international_football.png)

19. Across 17,769 international matches in 90 competitions, home sides playing in their own country won 50.0%, and between 49.2% and 52.0% in every era since 1872. At neutral venues the first named team won 41.7%, a gap of about 8 points.
20. Home advantage is stronger when the match counts: home sides won 51.8% of competitive matches at home against 48.0% of friendlies.
21. Goals per match fell from 4.28 before 1920 to 2.53 in 1970 to 1989, and have stayed between 2.53 and 2.69 since 1970. Friendlies make up 7,871 of the matches, and World Cup qualifiers 3,541.

![Qatar 2022 squads](images/qatar_2022_squads.png)

22. 158 of the 831 players named for Qatar 2022 played their club football in England. Five European leagues (England, Spain, Germany, Italy and France) held 453 players, 54.5%.
23. Two in three players, 550 of 831 (66.2%), played for clubs outside their own country. Every player in the Qatar and Saudi Arabia squads played at home.
24. Bayern Munich supplied 17 players, the most of any club, ahead of Manchester City and Barcelona with 16 each.
25. Ghana named the youngest squad at an average age of 24.7 and Iran the oldest at 28.9. Brazil entered ranked first in the world with 3 of its 26 players based in Brazil.

![Partners and sponsors](images/partners_and_sponsors.png)

26. Six brands backed all four World Cups from 2010 to 2022: adidas, Coca-Cola, Hyundai Kia and Visa as FIFA Partners, and Budweiser and McDonald's as World Cup Sponsors. 25 different brands held 54 deals across the four tournaments.
27. Chinese companies went from one deal (Yingli Solar, 2010 and 2014) to four (Wanda Group, Hisense, Mengniu and Vivo, 2018 and 2022). Gulf and Chinese companies held 6 of the 14 deals in 2022, against 2 of 14 in 2010.
28. The top tier followed the hosts: Emirates and Sony left after 2014, Qatar Airways and Wanda Group joined for 2018, Gazprom backed Russia 2018 only and QatarEnergy joined for Qatar 2022.

## Recommendations

These are proposals for anyone forecasting or scouting a World Cup.

1. Give the host some home advantage when forecasting a tournament, weighted to recent tournaments rather than the full history, since the host win rate has fallen from 62.7% overall to 48.5% since 2002.
2. Include extra time and penalty records when assessing knockout matches, since one knockout tie in three now goes past 90 minutes.
3. Judge teams from outside Europe and South America on their current squads, ranking and recent results, not on the title history.
4. Treat home advantage as a stable factor when rating international results, and give it more weight in competitive matches than friendlies.
5. Follow club league form alongside national team results when scouting a squad, since most players are based abroad.
6. Expect companies from the host country to join FIFA's top commercial tier, as Gazprom did for Russia 2018 and QatarEnergy for Qatar 2022.

![Findings](images/findings.png)

## How I Checked the Numbers

I loaded the cleaned data into DuckDB and wrote SQL views for each analysis question. I then wrote a Python script that recalculates 206 figures straight from the raw CSV files and the researched sponsor file with pandas and compares each one with the number written in the report and this README, and cross checks five of them against the SQL views. All 206 matched.

To run it:

```bash
pip install duckdb pandas numpy pillow cairocffi
cd python
python build_model.py           # prepares data/model/*.csv for Power BI
python build_database.py        # builds the database and runs the quality checks
python validate_findings.py     # checks 206 figures and stops on any mismatch
python make_pitch.py            # the moving floodlit pitch background
python make_icons.py            # the KPI icons and the spinning football
python make_trophy.py           # the gold trophy beside the title
python make_flags.py            # the host and winner flags
python make_worldmap.py         # the world map behind the team chart
python build_semantic_model.py  # Power BI semantic model
python build_report.py          # Power BI report pages
```

## Notes

Win rates count the result after extra time. A match settled on penalties counts as a draw for both teams.

World Cup results run from 1930 to 2018. The 2022 tournament appears only as squads, groups and fixtures because the data was compiled before it was played.

West Germany results are recorded as Germany in the source data, and Soviet Union results as Russia. East Germany is kept as a separate team.

In the international matches, the home team is the first named team. Where Home Stadium is false the match was played at a neutral venue.

Team coordinates are approximate country centres and are used only to place each team on the map.

Teams are grouped by their current confederation. Australia (in AFC since 2006) and Israel (UEFA) are placed where they play today. The 1938 entry recorded as Indonesia was the Dutch East Indies.

The partner and sponsor lists cover FIFA's two global tiers only. Regional and national supporters are not included. FIFA used a different structure before 2010, so the comparison starts there.

### Sponsor sources

FIFA: [FIFA sells out all sponsorship packages for Qatar 2022](https://inside.fifa.com/en/news/fifa-sells-out-all-sponsorship-packages-for-the-fifa-world-cup-qatar-2022-tm) and [QatarEnergy announced as FIFA Partner](https://inside.fifa.com/en/news/qatarenergy-announced-as-official-fifa-partner-for-the-fifa-world-cup-2022)

Inside World Football: [BYJU'S joins Qatar 2022 sponsor roster](https://insideworldfootball.com/?p=133456) and [Mengniu joins the Russia 2018 roster](https://insideworldfootball.com/?p=103056)

ISPO: [FIFA partners and sponsors at Russia 2018](https://ispo.com/es/node/10166)


HispanicAd: [2010 World Cup partners and sponsors](https://hispanicad.com/?p=800424)

Sportcal: [FIFA partner and sponsor tiers for 2010](https://www.sportcal.com/pressreleases/mtn-signs-global-deal-as-first-african-fifa-world-cup-sponsor-until-2010)

[Connect with me on LinkedIn](https://www.linkedin.com/in/umoh-charity-7065a5105/)
