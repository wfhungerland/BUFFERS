# Erbsenzählen: The defeated enemy (01.12.2026)

Geprüft: abstract.tex, body.tex, appendix.tex, backmatter.tex, refs.bib, submission/highlights.tex, title_page.tex, cover_letter.tex (rund 14.000 Wörter), acht Durchgänge, Zahlen gegen results/*.md und per Nachrechnung. Ergebnis: 3 muss, 11 sollte, 3 kann.

Nachgerechnet und ohne Befund: Anteile in Tabelle B.1 (Anteil erklärt aus erwartet/beobachtet), Fondsdefizite (91 % und 40 %; 47,81 − 52,04 = −4,23; 3,18 + 1,44 = 4,62), Gesetzesrecall (20 + 1 + 2 = 23), bestätigte Hauptbestimmungen (168 − 96 = 72), SPD-Verlust (38,5 − 23,0 = 15,5), Odds-Faktoren (e^0,48 = 1,62; e^1,44 = 4,2), Schwelle 1,75 × Beitragsbemessungsgrenze (rund 177.000 €), Holm- und BH-Werte der Testtabelle, Handelszahlen gegen results/trade_iv.md, Rückkehr-Checks gegen results/kkk_round4.md, Aufteilung gegen results/kkk_round5.md. Alle Zitate stehen in refs.bib.

## Muss

1. muss · Logik · body.tex, Abschnitt 8.2, und abstract.tex. Der neue Satz „the unemployment trigger works through benefits“ und der Befund, dass Kündigungsschutzkürzungen vor 2005 nicht auf steigende Arbeitslosigkeit folgten (0,00, s.e. 0,27), widersprechen dem Abstract, das Kündigungsschutz ausdrücklich unter den Kürzungen nennt, die steigender Arbeitslosigkeit folgten. Kleinste Lösung: den Abstract auf den gepoolten Befund einschränken.

Zu ersetzen:
```
shows that cuts to dismissal protection, unemployment benefits, sick pay and short-time work followed rises in unemployment over the preceding year,
```
Neu:
```
shows that cuts to dismissal protection, unemployment benefits, sick pay and short-time work, most of them benefit cuts, followed rises in unemployment over the preceding year,
```

2. muss · Logik · body.tex, Einleitung, Beitragsabsatz. „a complete national record“ widerspricht Abschnitt 9 („systematic but not complete“, zwei fehlende Gesetze, schwächerer Recall vor 1977). Zugleich steht „dates ... to the month“ zweimal im selben Absatz.

Zu ersetzen:
```
This paper offers a complete national record instead, which includes minor laws and laws at the margin, dates them to the month and codes their stated motives. It separates the unemployment channel from the output channel within one country over six decades, dates reforms to the month, and distinguishes
```
Neu:
```
This paper offers a systematic national record instead, which includes minor laws and laws at the margin, dates them to the month and codes their stated motives. It separates the unemployment channel from the output channel within one country over six decades and distinguishes
```

3. muss · Grammatik/Logik · body.tex, Abschnitt 4, Absatz 1. Der Nachsatz „except for the 2019 rule“ hängt am Sinken der Arbeitslosigkeit statt an den Kürzungen.

Zu ersetzen:
```
After 2003 the cuts stopped, and after 2005 unemployment fell, except for the 2019 rule for bank staff.
```
Neu:
```
After 2003 the cuts stopped, except for the 2019 rule for bank staff, and after 2005 unemployment fell.
```

## Sollte

4. sollte · Logik · body.tex, Abschnitt 8, Einstieg. „became more costly“ ist kausal, Abschnitt 8.2 spricht nur von „consistent with“.

Zu ersetzen:
```
and from 2013 loosening dismissal protection became more costly as the radical right grew.
```
Neu:
```
and from 2013 loosening dismissal protection may have become more costly as the radical right grew.
```

5. sollte · Logik · body.tex, Abschnitt 8.2, Absatz 3. „strongest for employment protection“ passt nicht zu den gleich großen Komponenten (−0,5 und −0,5), die der nächste Satz nennt.

Zu ersetzen:
```
The effect is strongest for employment protection.
```
Neu:
```
The effect is clearest for employment protection.
```

6. sollte · Logik · appendix.tex, Tabelle D.1, Zeile Radical-right parties. Dieselbe Formulierung wie in Befund 5.

Zu ersetzen:
```
strongest for employment protection, none for pension or sick-pay cuts;
```
Neu:
```
clearest for employment protection, none for pension or sick-pay cuts;
```

7. sollte · Logik · body.tex 8.2 gegen appendix.tex, Absatz Feedback. Der Haupttext nutzt den Anstieg der radikalen Rechten nach Liberalisierungen als Beleg für die Rückkehr-Lesart, der Anhang sagt, die Bewegung davor schließe eine saubere Backlash-Lesart aus. Den Haupttext abschwächen.

Zu ersetzen:
```
and the radical-right vote tends to rise after liberalisations (appendix~\ref{app:gap}).
```
Neu:
```
and the radical-right vote tends to be higher in the years after liberalisations, though it also moves before them (appendix~\ref{app:gap}).
```

8. sollte · Verweise · appendix.tex, Notiz zu Tabelle D.1. Die Tabelle steht jetzt selbst in Anhang D und verweist auf sich selbst.

Zu ersetzen:
```
Details in appendix~\ref{app:gap}.}
```
Neu:
```
Details in the paragraphs below.}
```

9. sollte · Grammatik · appendix.tex, Notiz zu Tabelle D.4 (Election design: robustness). „Before the 267 IMF windows“ ist schief.

Zu ersetzen:
```
Before the 267 IMF windows with pre-election data,
```
Neu:
```
Across the 267 IMF windows with pre-election data,
```

10. sollte · Verweise · appendix.tex, Absatz Varieties of capitalism. refs.bib enthält hall2001, das nirgends zitiert wird; der Absatz ist die passende Stelle.

Zu ersetzen:
```
Post-2005 interaction with the rise in unemployment by group,
```
Neu:
```
Groups follow \citet{hall2001}. Post-2005 interaction with the rise in unemployment by group,
```

11. sollte · Zahlen · appendix.tex, Absatz Fiscal space. Die Ausgangszahl 4,44 erwarteter Kürzungsjahre 2005–26 weicht von 4,7 (Tabelle B.1, results/kkk_round5.md: 4,74) ab, ohne Erklärung. Vermutlich kleinere Stichprobe, weil r − g erst später vorliegt.

Zu tun: In results der Fiscal-space-Rechnung die Stichprobe nachsehen und im Absatz ergänzen, etwa „(on the smaller sample with r − g data)“.

12. sollte · Konsistenz · body.tex, Abschnitt 4, Absatz 2. „over the previous three years“ widerspricht der Tabellennotiz („up to and including the year of passage“).

Zu ersetzen:
```
Unemployment had risen over the previous three years in 53 percent of all years
```
Neu:
```
Unemployment had risen over the three years up to and including the year in 53 percent of all years
```

13. sollte · Verweise · backmatter.tex, Data availability. UN Comtrade und World Bank (neu für den Handelstest, Extrakte im Repo) fehlen in der Quellenliste.

Zu ersetzen:
```
and the IMF reform database (via the replication deposit of \citealt{ciminelli2022}).
```
Neu:
```
the IMF reform database (via the replication deposit of \citealt{ciminelli2022}), UN Comtrade and the World Bank's World Development Indicators; the repository contains the Comtrade extracts used here.
```

14. sollte · Redundanz · body.tex, Abschnitt 8.2. Die Werte 9,4 % gegen rund 6 % stehen im Absatz davor schon. Den Rückverweis kürzen.

Zu ersetzen:
```
Large radical-right gains followed years of frequent liberalisation (9.4 percent of the years before such elections, against 5.6 percent before the others),
```
Neu:
```
Large radical-right gains followed years of frequent liberalisation (the 9.4 percent above, against 5.6 percent before the other elections),
```

## Kann

15. kann · Konsistenz · Begriffe „post-Hartz correction“, „correction after Hartz“, „post-Hartz shift“ stehen nebeneinander für dieselbe Sache. Gewollt? Vorschlag: überall „correction after Hartz“.

Zu tun: Bei Bedarf in body.tex („the post-Hartz shift“) und appendix.tex (Tabellenzeile „Post-Hartz correction“) vereinheitlichen.

16. kann · Konsistenz · Deutscher Anteil der radikalen Rechten: 4,7 % 2013 (AfD, CPDS) im Haupttext, im Anhang „Fringe vote in the German model“ aber alle Rechtsparteien (NPD, REP, DVU, AfD). Gewollt, die Definition je nach Stelle zu wechseln?

Zu ersetzen:
```
The German radical-right vote rose from 4.7 percent in 2013 to 20.8 percent in 2025 \citep{bwl2025}; before 2013 it was small.
```
Neu:
```
The AfD's vote rose from 4.7 percent in 2013 to 20.8 percent in 2025 \citep{bwl2025}; before 2013 the radical right was small.
```

17. kann · Rechtschreibung · appendix.tex, Absatz Trade compensation. „Chinese imports“ ist mehrdeutig (Importe Chinas oder aus China).

Zu ersetzen:
```
and the rise of Chinese imports in the other twenty countries
```
Neu:
```
and the rise of imports from China in the other twenty countries
```

Nicht geprüft: die Fakten selbst (Quellen, Gesetzesinhalte, Umfragewerte); dafür ist /check zuständig.
