# Blinde Nachkodierung: Anleitung

Ziel: Eine Person kodiert 36 Gesetze, ohne die bisherigen Codes zu kennen. Das prüft, ob die KI-Kodierung verlässlich ist.

1. Datei öffnen: `coding/human_check_sheet.csv` (in Excel: Daten > Aus Text/CSV, Kodierung UTF-8).
2. Je Zeile die Beschreibung lesen, bei Zweifeln die Quelle in Spalte `sources` öffnen.
3. Vier Spalten ausfüllen:
   - `core_or_not`: **core** (Kündigungsschutz, Arbeitslosengeld, Lohnfortzahlung, Kurzarbeit), **margin** (atypische Arbeit, Grundsicherung, aktive Arbeitsmarktpolitik, Mindestlohn), **pension** oder **other**.
   - `direction`: **cut** (weniger Rechte, niedrigere oder kürzere Leistungen, strengere Bedingungen), **expansion**, **mixed**, **deregulation** (Lockerung von Regeln, etwa Kündigungsschutz), **re-regulation**.
   - `size`: **1** klein, **2** mittel, **3** groß (eine große Gruppe verliert oder gewinnt deutlich).
   - `comment`: frei.
4. Datei unter gleichem Namen speichern (CSV, UTF-8) und hier im Chat hochladen.
5. Ich rechne dann Übereinstimmung und Kappa aus (`python3 scripts/human_check.py score`) und trage das Ergebnis in Anhang A ein.

Dauer: etwa drei bis vier Stunden. Am besten kodiert jemand mit Kenntnis im Arbeits- oder Sozialrecht, nicht du selbst.
