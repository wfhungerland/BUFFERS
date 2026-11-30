# Cross-country macro and political panel, 1965-2025: source note

File: `xc_panel.csv`, long format: `country, year, variable, value, source, confirmed`. 21 countries (AUS AUT BEL CAN CHE DEU DNK ESP FIN FRA GBR GRC IRL ITA JPN NLD NOR NZL PRT SWE USA) x 61 years x 17 variables = 18,605 rows. The grid is complete: a missing value has an empty `value` and `source` = "not obtained ...". Compiled 2026-11-30. The build script is `build_xc.py` in the session scratchpad. The raw downloads are in `/home/user/buffers/data/raw/xc/` and are not checked in.

**`confirmed`**: `true` means the value, or the figures it is computed from, was seen in the named fetched source. `false` means the value comes from a coding rule, was carried forward, or was computed by an earlier compiler (see each variable). Empty means not obtained.

**Germany**: West Germany (AMECO `D_W`) until 1990, Germany from 1991, for every AMECO variable. For real GDP growth the West German series is used up to and including 1991, because AMECO has no all-German level for 1990. CPDS `DEU` before 1991 is West Germany.

## Variables
| variable | definition | source | coverage | confirmed |
|---|---|---|---|---|
| `unemp_rate` | Unemployment rate, % of labour force | AMECO `1.0.0.0.ZUTN` (Eurostat definition). Gaps in AMECO filled with the OECD harmonised rate (`OECD.SDD.TPS,DSD_LFS@DF_IALFS_UNE_M`, annual, SA, 15+): AUS, CAN and NZL 2025, NZL 1965-66 | all country-years except GBR 1965-70 and NOR 1971 (in neither source) | true |
| `output_gap` | Actual minus potential GDP, % of potential | AMECO `1.0.0.0.AVGDGP`. AMECO has no output gap for AUS, CAN, CHE, JPN, NOR, NZL; for these the OECD Economic Outlook 119 `GAP` (`OECD.ECO.MAD,DSD_EO@DF_EO`) is used | AMECO countries 1965-2025, except GBR from 1971 and USA from 1967; OECD countries from 1985 (NZL from 1989) | true |
| `gdp_growth_real` | % change of real GDP on the previous year | computed from AMECO `1.1.0.0.OVGD` (GDP at 2020 reference levels) | complete | true |
| `gg_gross_debt` | General government consolidated gross debt, % of GDP (EDP definition, linked with former definitions) | AMECO `1.0.319.0.UDGGL`, the longest linked series. Plain `UDGG` mostly starts in 1995 | ITA 1965-; BEL, USA 1969-; most others 1970-; DNK 1971-; PRT 1973-; NLD 1975-; FRA 1977-; NOR 2000-2024. **None** for AUS, CAN, CHE, NZL | true |
| `gg_net_lending` | General government net lending (+) / borrowing (-), % of GDP | AMECO `1.0.319.0.UBLG`. No linked variant exists (`UBLGL` returned nothing; `UBLGE` has the same span) | FRA, USA 1965-; FIN 1975-; JPN 1981-2024; GBR 1987-; DEU 1991-; SWE 1993-; others 1995-. **None** for AUS, CAN, NZL | true |
| `gov_left1`, `gov_cent1`, `gov_right1` | Cabinet posts of left / centre / right parties, % of all posts, weighted by days | CPDS 1960-2020 (Update 2022) | 1965-2020; ESP from 1977, PRT from 1976, GRC blank 1968-73. DEU `gov_left1` 2021-25 from `politics_annual.csv` (computed with the CPDS method from the Bundestag Datenhandbuch, `false`) | true (DEU 2021-25 false) |
| `gov_type` | CPDS government type code (codebook: 1 single-party majority, 2 minimal winning coalition, 3 surplus coalition, 4 single-party minority, 5 multi-party minority, 6 caretaker, 7 technocratic; labels from the CPDS codebook, not re-fetched) | CPDS | 1965-2020, same gaps as above | true |
| `euro_member` | 1 if in the euro area that year | CPDS `emu`, 1965-2020. Before 1999, where the CPDS row is blank (ESP, PRT, GRC dictatorship years), 0. 2021-25 carried forward from 2020 | complete | true; 2021-25 false |
| `euro_entry_year` | first year with CPDS `emu` = 1 | CPDS: 1999 for AUT BEL DEU ESP FIN FRA IRL ITA NLD PRT; 2001 for GRC | members only | true |
| `maastricht_period` | 1 in 1992-98 for EMU entrants, else 0 | coding rule from the brief, applied to all 11 entrants including GRC. Greece was assessed later (entry 2001); a user may prefer 1992-2000 for GRC | complete | false (rule) |
| `election_year` | 1 if a national parliamentary election took place | 1965-2020: CPDS `elect`. 2021-2023: ParlGov 2024 `view_election` (parliament), whose data end on 2023-06-25. DEU 2021-25: `politics_annual.csv` (Datenhandbuch 1.2) | 1965-2022 for all except USA (to 2020); FIN and GRC also 2023 (election before the ParlGov cut-off); DEU to 2025 | true |
| `n_elections` | number of parliamentary elections in the year | ParlGov dates where available, else CPDS. Two elections: GBR 1974, IRL 1982, GRC 1989, 2012, 2015, 2023, ESP 2019 | as `election_year` | true |
| `election_date` | ISO date(s), `;`-separated | ParlGov where available, else CPDS | election years only | true |

## Sources (all fetched 2026-11-30)
- AMECO online, `https://ec.europa.eu/economy_finance/ameco/wq/series?fullVariable=<code>&countries=<ISO list incl. D_W>&years=1960,...,2027&lastYear=0&defaultCountries=0`, User-Agent header, HTML table parsed. Current online vintage; the latest years may be revised.
- OECD SDMX: [Economic Outlook 119, GAP and UNR](https://sdmx.oecd.org/public/rest/data/OECD.ECO.MAD,DSD_EO@DF_EO,/AUS+CAN+CHE+JPN+NOR+NZL+DEU+USA.GAP+UNR.A?format=csvfilewithlabels); [harmonised unemployment rates](https://sdmx.oecd.org/public/rest/data/OECD.SDD.TPS,DSD_LFS@DF_IALFS_UNE_M,1.0/AUS+CAN+NZL+GBR+NOR+USA+JPN+CHE..._Z.Y._T.Y_GE15..A?format=csvfilewithlabels).
- CPDS: Armingeon et al., Comparative Political Data Set 1960-2020 (Update 2022), [Harvard Dataverse datafile 6770136](https://dataverse.harvard.edu/api/access/datafile/6770136) (tab-delimited ingest despite the `.dta` name). A Dataverse search found no copy covering 2021 or later; cpds-data.org did not answer.
- ParlGov 2024 release, [doi:10.7910/DVN/2VZ5ZC](https://doi.org/10.7910/DVN/2VZ5ZC), `view_election.tab` ([datafile 10437092](https://dataverse.harvard.edu/api/access/datafile/10437092)). It has no USA. parlgov.org, Wikipedia and IPU Parline were blocked by the proxy.

## Checks
- CPDS `elect` and ParlGov agree on every election year 1965-2020 (USA is not in ParlGov). Exact dates differ by a few days in some cases (FIN 1966-87, FRA 1967-2007: CPDS gives the first round, ParlGov the second; NOR 1989-97; AUS 2016; CAN 2015; NLD 1971; PRT 1979). `election_date` uses the ParlGov date where one exists.
- AMECO and OECD HUR agree closely where both exist (AUS 2024: 4.015 vs 4.014; NZL 1967: 0.078 vs 0.096).

## Gaps (not obtained)
- Output gap before 1985 for AUS, CAN, CHE, JPN, NOR (NZL before 1989); GBR 1965-70; USA 1965-66.
- Gross debt for AUS, CAN, CHE, NZL entirely; NOR before 2000 and 2025; most countries before 1970.
- Net lending for AUS, CAN, NZL entirely; before 1995 for most countries; West Germany before 1991.
- CPDS government variables for 2021-25 (all countries except DEU `gov_left1`).
- Elections after 2023-06-25 (all countries except DEU), and USA 2021-25.
- Unemployment: GBR 1965-70, NOR 1971.
