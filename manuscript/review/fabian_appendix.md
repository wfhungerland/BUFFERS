# /fabian: Anhang (latex/appendix.tex)

Datei: /home/user/buffers/latex/appendix.tex (233 Zeilen, rund 6.300 Wörter).
Regeln: keine Zahl geändert, britische Schreibung, kein langer Gedankenstrich. Jeder Alt-Text kommt in der Datei genau einmal vor.

## Größere Befunde

### A1 Suchprotokoll: zwei Recall-Prüfungen ineinander verknäult

Stelle: Data and coding > Search protocol.
Problem: Der Absatz erzählt die erste Prüfung, springt zur Gesamtzahl, verweist auf die zweite Prüfung „below“ und erklärt sie erst sechs Sätze später. Die Rechnung 166 + 2 = 168 ist nur mit Mühe nachvollziehbar. Passiv verdeckt, wer gesucht hat.

Alt:
```
For every year from 1965 to 2026, laws were identified from the Bundestag's records of legislative proceedings
```
Neu:
```
For every year from 1965 to 2026, I searched for laws in the Bundestag's records of legislative proceedings
```

Alt:
```
As a check on recall, of 65 laws in an earlier coding built around downturns, 59 were also found by the year-by-year search; two were missed and added afterwards (a 1974 tax-reform law and a 2016 minimum-income law), and four are ordinances outside the frame. The search found 166 laws in total, including the two added after the first check; a check against the IAB chronicle added two more (see below), giving 168, 167 of them with a known date of passage.
```
Neu:
```
Two checks tested recall. The first used an earlier coding built around downturns. Of its 65 laws, the year-by-year search found 59. It missed two, which were then added (a 1974 tax-reform law and a 2016 minimum-income law); the other four are ordinances outside the frame. With these two, the search found 166 laws. The second check added two more, giving 168 laws, 167 of them with a known date of passage.
```

Alt:
```
A second recall check used the IAB chronicle of changes to the Labour Promotion Act 1969--93.
```
Neu:
```
The second check used the IAB chronicle of changes to the Labour Promotion Act 1969--93.
```

Alt:
```
because it concerned newcomers without German insurance records; coding it as a core cut adds
```
Neu:
```
because it concerned newcomers without German insurance records. Coding it as a core cut adds
```

### A2 Fondsdefizite doppelt berichtet

Stelle: Explaining the shortfall > „Fund reserves and benefit duration“ und „Fund deficits“.
Problem: Beide Absätze nennen 91 und 40 Prozent, die Reserve von 25,8 Mrd. Euro und die Abrechnung 2025 (einmal gerundet 4.2/4.6/3.2/1.4, einmal 4.23/4.62/3.18/1.44). Der Leser liest dieselben Zahlen zweimal in zwei Genauigkeiten. Der erste Absatz sollte das Argument tragen, der zweite die Belege.

Alt:
```
In 2025 the fund ran a deficit of 4.2 billion euros, 4.6 billion after settlement with the levy-financed reserves for insolvency and winter-employment benefits; it used up its remaining reserve of 3.2 billion and took a federal loan of 1.4 billion \citep{ba2026e,ba2026d}, and no core cut followed by November 2026.
```
Neu:
```
In 2025 the fund used up its remaining reserve and took a federal loan (paragraph ``Fund deficits'' below), and no core cut followed by November 2026.
```

### A3 Große Koalitionen doppelt berichtet

Stelle: Explaining the shortfall > „Grand coalitions“.
Problem: Das Intervall 0,02 bis 6 steht schon unter „Political controls“. Der eigene Absatz fügt nur „one core cut in sixteen years“ hinzu und steht ohne Bezug zwischen Handel und Fondsdefiziten.

Alt:
```
\paragraph{Grand coalitions.} Only one core cut, the 2019 rule, passed in the sixteen grand-coalition years since 1968; unemployment fell in most of these years, and the odds ratio of a grand coalition has a 95 percent interval of 0.02 to 6.
```
Neu:
```
\paragraph{Grand coalitions.} Only one core cut, the 2019 rule, passed in the sixteen grand-coalition years since 1968, but unemployment fell in most of these years; the odds ratio is uninformative (see ``Political controls'' in appendix~\ref{app:robust}).
```

### A4 Kandidaten tragen in Tabellen und Absätzen verschiedene Namen

Stelle: tab:gap, tab:tests, Absatztitel.
Problem: Derselbe Kandidat heißt „Bargaining coverage“ (tab:gap), „Drift“ (Absatz) und wieder „Bargaining coverage“ (späterer Absatz); „Hartz and the Left Party“ (tab:gap) heißt „Left Party veto“ (tab:tests); „Coordinated-market equilibrium“ heißt im Absatz „Varieties of capitalism“. Der Leser kann Tabelle und Beleg nicht sicher zuordnen. „Drift“ ist zudem ein selbst geprägter Begriff ohne Erklärung.

Alt:
```
\paragraph{Drift.} Collective-bargaining coverage fell
```
Neu:
```
\paragraph{Bargaining coverage and employers' demands.} Collective-bargaining coverage fell
```

Alt:
```
\paragraph{Bargaining coverage.} Adjusted bargaining coverage from
```
Neu:
```
\paragraph{Bargaining coverage: estimates.} Adjusted bargaining coverage from
```

Alt:
```
Left Party veto: radical-left vote share, panel
```
Neu:
```
Hartz and the Left Party: radical-left vote share, panel
```

Alt:
```
\paragraph{Varieties of capitalism.} Groups follow
```
Neu:
```
\paragraph{Coordinated-market equilibrium.} Groups follow
```

### A5 „Economic judgements“: zwei Sätze ohne Verbindung

Stelle: Attention measures > Economic judgements.
Problem: Nach der Abbildungsbeschreibung folgen zwei lose Fakten (Wähler gewichten die Volkswirtschaft; die Koalition zerbrach im November 2024). Der Leser erfährt nicht, was die Abbildung für das Argument zeigt. Die Bildunterschrift sagt es: 2024 urteilten die Befragten über die eigene Lage besser als in früheren Krisen.

Alt:
```
Figure~\ref{fig:judgements} shows the balance of good over bad judgements of the national economy and of respondents' own situation. Voters weigh the national economy when they vote \citep{kinder1981}. In November 2024 the governing coalition broke up.
```
Neu:
```
Figure~\ref{fig:judgements} shows the balance of good over bad judgements of the national economy and of respondents' own situation. In the slump of 2022--24 respondents judged their own situation better than in the slumps of 1993 and 2003. Voters weigh the national economy when they vote \citep{kinder1981}; in November 2024 the governing coalition broke up.
```
Offen: Der Satz zur Koalition hat weiter keinen Bezug zum Argument. Entweder einen Grund mit Beleg ergänzen oder den Satz streichen.

### A6 Krise 2022–25: Überschneidung mit „Unemployment response“ und wechselnde Bezugsjahre

Stelle: Robustness > „The slump of 2022--25“ und „Unemployment response“.
Problem: 0.29, 0.35, 0.55, 0.38 und 0.29 bis 1.08 stehen in beiden Absätzen, einmal positiv, einmal mit Minuszeichen. Der Slump-Absatz wechselt die Basis dreimal („Measured from peak to trough“, „Measured from 2015--18“, „Measured from before the slump“) und schließt mit einer Aussage über junge Leute, die zwei Sätze vorher schon steht.

Alt:
```
Measured from before the slump, the burden fell on entrants rather than incumbents: young people's job-finding rate fell most.
```
Neu:
```
The burden fell on entrants more than on incumbents.
```

Alt:
```
In annual regressions, however, the response since 2007 has been weaker than before (0.29 in 2007--21 and 0.35 in 2022--25, against 0.55); for 2022--25 the difference is significant with the OECD gap and imprecise with the AMECO gap.
```
Neu:
```
In annual regressions, however, the response since 2007 has been weaker than before (in absolute terms 0.29 in 2007--21 and 0.35 in 2022--25, against 0.55; ``Unemployment response'' above); for 2022--25 the difference is significant with the OECD gap and imprecise with the AMECO gap.
```

Alt:
```
Measured from peak to trough of the output gap, unemployment rose by 0.38 points per point of gap in 2022--25, against 0.29 to 1.08 in the five downturns between 1965 and 2005.
```
Neu: Satz streichen (steht wortgleich im Slump-Absatz).
```
```

### A7 Parlamentarische Aufmerksamkeit: Kernsatz unklar

Stelle: Attention measures > Parliamentary attention in detail.
Problem: „It is consistent with the occasion fading from view“ benutzt „occasion“ als selbst geprägten Begriff ohne Erklärung; der Satz folgt auf die Aussage, dass die Variable nichts vorhersagt, und wirkt deshalb wie eine Rettung. Klarer: was sie zeigt und was nicht.

Alt:
```
It is consistent with the occasion fading from view.
```
Neu:
```
It shows only that rising unemployment, the usual occasion for core cuts, drew less debate.
```

## Kleinere Befunde

### Ak1 Leere oder fragmentarische Absatzanfänge

Alt:
```
\paragraph{Files.} See the data availability statement.

```
Neu: Absatz streichen (die Data-availability-Erklärung steht ohnehin im Rahmen).
```
```

Alt:
```
\paragraph{Insider fear.} Share of employed respondents (full-time, part-time, short-time work) answering that their own job is at risk, Politbarometer 1989--2024, weighted annual means. Regression on the unemployment rate:
```
Neu:
```
\paragraph{Insider fear.} Employees' fear for their own job follows the level of unemployment, not its rise, and does not predict core cuts. The measure is the share of employed respondents (full-time, part-time, short-time work) answering that their own job is at risk, Politbarometer 1989--2024, weighted annual means. Regression on the unemployment rate:
```

Alt:
```
\paragraph{Feedback.} Change in the fringe vote share from the year before a liberalisation, country and year fixed effects:
```
Neu:
```
\paragraph{Feedback.} Do liberalisations feed the fringe? The outcome is the change in the fringe vote share from the year before a liberalisation, with country and year fixed effects:
```

### Ak2 Logikfehler und unklare Wörter

Alt:
```
Nineteen topic dictionaries were counted on all plenary records;
```
Neu:
```
Hits of nineteen topic dictionaries were counted in all plenary records;
```

Alt:
```
The coefficient is positive in every specification, significant at 10 percent in 58 percent and at 5 percent in 38 percent of them.
```
Neu:
```
The coefficient is positive in every specification. It is significant at 10 percent in 58 percent of them and at 5 percent in 38 percent.
```

Alt:
```
Problem categories of the Politbarometer were grouped into topics;
```
Neu:
```
I grouped the problem categories of the Politbarometer into topics;
```

### Ak3 Überlange Sätze

Alt:
```
In the United Kingdom the Thatcher governments doubled the qualifying period for unfair-dismissal claims (1979, 1985) and abolished the earnings-related supplement to unemployment benefit (1980--82) as unemployment rose towards 12 percent; New Labour reversed part of this as unemployment fell, and the coalition government restored the two-year period in 2012.
```
Neu:
```
In the United Kingdom the Thatcher governments doubled the qualifying period for unfair-dismissal claims (1979, 1985) and abolished the earnings-related supplement to unemployment benefit (1980--82) as unemployment rose towards 12 percent. New Labour reversed part of this as unemployment fell, and the coalition government restored the two-year period in 2012.
```

Alt:
```
The search had found 20 of them; one more had been added after the first check. Two were missing:
```
Neu:
```
The search had found 20 of them, and one more had been added after the first check. Two were missing:
```

Alt:
```
Within 2022--25, rising inflows into unemployment account for about two thirds of the rise, starting from an unusually low level and without reaching the rates of 2008--09 \citep{ba2025}; manufacturing lost about half a million jobs between 2019 and 2025.
```
Neu:
```
Within 2022--25, rising inflows into unemployment account for about two thirds of the rise; they started from an unusually low level and stayed below the rates of 2008--09 \citep{ba2025}. Manufacturing lost about half a million jobs between 2019 and 2025.
```

Alt:
```
Nor did employers lose interest in legislation: in 1996 all employers' associations
```
Neu:
```
Employers did not lose interest in legislation. In 1996 all employers' associations
```

Alt:
```
The unions' positions in the same reports mirror these.
```
Neu:
```
The unions took the opposite side each time.
```
(Gleicher Wortlaut wie im Haupttext, Abschnitt 8.4.)

### Ak4 Kontrastformeln mit KI-Klang

Alt:
```
They are a check on consistency, not on the completeness of the search.
```
Neu:
```
They check consistency; the completeness of the search rests on the two recall checks.
```

Alt:
```
but most of this shortfall is a downgrade of potential output, not idle capacity
```
Neu:
```
but most of this shortfall reflects a downgrade of potential output; idle capacity accounts for little
```

### Ak5 Dichte Zahlenreihen

Alt:
```
unemployment flat at the 2025 level, 0.81 and 0.25 (probability of at least one, 0.61 and 0.23); a rise of one point by 2028, 0.98 and 0.31 (0.69 and 0.28); a rise of three points, 1.36 and 0.47 (0.84 and 0.40).
```
Neu:
```
with unemployment flat at the 2025 level, 0.81 and 0.25 (probability of at least one: 0.61 and 0.23); with a rise of one point by 2028, 0.98 and 0.31 (0.69 and 0.28); with a rise of three points, 1.36 and 0.47 (0.84 and 0.40).
```

Alt:
```
(on the sample with interest-rate data, hence below the 4.7 of appendix table~\ref{tab:share})
```
Neu:
```
(below the 4.7 of table~\ref{tab:share} because the sample is restricted to years with interest-rate data)
```

## Zählung

Größere Befunde: 7 (A1 bis A7). Kleinere Befunde: 5 Bündel (Ak1 bis Ak5) mit 15 Stellen.
