# Checks after the panel review (8 December 2026)

## 1. Leave one cluster out (annual Firth logit, du3)

| Sample | du3 | s.e. | z | Cut years |
|---|---|---|---|---|
| All years | +0.48 | 0.19 | 2.48 | 13 |
| Without 1981-83 | +0.36 | 0.22 | 1.65 | 10 |
| Without 1992-97 | +0.42 | 0.21 | 1.96 | 8 |
| Without 2002-03 | +0.56 | 0.21 | 2.64 | 11 |
| Without all three clusters | +0.14 | 0.33 | 0.42 | 3 |

## 2. Share explained by low unemployment, evaluated from a later start (annual, du3; model fitted on 1968-2004)

| Evaluation years | E actual | E pre-2005 conditions | Observed | Share |
|---|---|---|---|---|
| 2005-2026 | 4.7 | 7.3 | 1 | 0.40 |
| 2009-2026 | 3.8 | 6.0 | 1 | 0.43 |
| 2013-2026 | 3.2 | 4.6 | 1 | 0.39 |

## 3. Monthly model by target (Firth logit on u(m-1) - u(m-13))

| Target | Coefficient | s.e. | Events |
|---|---|---|---|
| Core cuts | +0.79 | 0.25 | 16 |
| Pension cuts (placebo) | -0.26 | 0.32 | 13 |
| Margin cuts | +0.16 | 0.23 | 22 |

## 4. Fund deficits by financing (deficit or federal money in t-1 or t-2) and core cuts in t

| Group | Years | Core-cut years | Share |
|---|---|---|---|
| Deficit covered at least partly by federal money | 32 | 10 | 0.31 |
| Deficit without federal money (reserves) | 15 | 1 | 0.07 |
| No deficit | 12 | 2 | 0.17 |
| Federal money, before 2005 | 23 | 10 | 0.43 |
| Federal money, since 2005 | 9 | 0 | 0.00 |

Years since 2005 after a deficit with federal money: [2005, 2006, 2007, 2011, 2012, 2021, 2022, 2023, 2026]
Years after a deficit without federal money: [1968, 1969, 1970, 1971, 1972, 1973, 1974, 1975, 1980, 1987, 1988, 1992, 2009, 2010, 2025]

## 5. Wild cluster bootstrap (Rademacher, restricted, 1,999 draws) for post-2005 x fall in unemployment

| Outcome | Sample | Coefficient (pp) | Bootstrap p |
|---|---|---|---|
| OECD index for regular contracts falls by more than 0.05 | all 21 | -0.60 | 0.316 |
| OECD index for regular contracts falls by more than 0.05 | without Greece | -0.31 | 0.709 |
| Replacement rate falls by more than 2 points | all 21 | -0.79 | 0.695 |
| Replacement rate falls by more than 2 points | without Greece | +0.43 | 0.521 |
| IMF: liberalisation, core | all 21 | -0.09 | 0.860 |
| IMF: liberalisation, core | without Greece | +0.62 | 0.576 |

## 6. Event study around national unemployment peaks (21 OECD countries)

Peak: highest rate within three years either side, at least 2 points above the minimum of the previous five years and followed by a fall of at least 1.5 points within four years. Deep defeat: a fall of at least 3 points within six years.
Peaks (47): AUS 1983, AUS 1988, AUT 2005, BEL 1996, CAN 1983, CAN 1993, CAN 2020, DEU 1985, DEU 1997, DEU 2005, DNK 1982, DNK 1993, DNK 2011, DNK 2012, ESP 1987, ESP 1994, ESP 2013, FIN 1968, FIN 1978, FIN 1994, GBR 1984, GBR 1993, GBR 2011, GRC 1999, GRC 2013, IRL 1976, IRL 1985, IRL 1986, IRL 1993, IRL 2012, ITA 2014, NLD 1982, NLD 2005, NLD 2014, NOR 1993, NZL 1991, PRT 1985, PRT 1995, PRT 1996, PRT 2013, SWE 1983, SWE 1994, USA 1975, USA 1982, USA 1992, USA 2010, USA 2020

Linear probability models, country and year fixed effects, s.e. clustered by country; coefficients in percentage points relative to years outside the windows.

| Outcome | Years | Run-up (t-3 to t) | After the peak (t+1 to t+5) | Difference | After a deep defeat minus after other peaks | N |
|---|---|---|---|---|---|---|
| OECD index for regular contracts falls by more than 0.05 | 1986-2025 | +5.2 (3.2) | +0.3 (2.0) | -4.9 (4.3) | +2.2 (3.1) | 835 |
| Replacement rate falls by more than 2 points | 1973-2020 | +5.7 (2.8) | +2.1 (4.6) | -3.6 (4.3) | +2.3 (5.0) | 972 |
| IMF: liberalisation, core | 1973-2013 | +4.9 (1.9) | +0.2 (1.8) | -4.6 (3.0) | +5.1 (3.2) | 861 |
