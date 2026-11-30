# Einreichen: Schritt für Schritt

Vorher: dienstliche Freigabe einholen. Ohne Freigabe nichts hochladen.

## 1. SSRN (Working Paper)

1. [ssrn.com](https://www.ssrn.com) öffnen, anmelden oder kostenlos registrieren.
2. „Submit a Paper“ wählen.
3. Datei hochladen: `manuscript/submission/Hungerland (2026) The defeated enemy (working paper).pdf`.
4. Titel, Abstract, Schlagwörter und JEL-Codes von Seite 1 übernehmen.
5. Alternativ: beim EJPE-Upload das Häkchen „post on SSRN“ setzen; dann entfällt Schritt 1.

## 2. European Journal of Political Economy

Das Journal begutachtet einseitig anonym: Der Name darf im Manuskript stehen.

1. Platzhalter in eckigen Klammern ausfüllen: Affiliation, Adresse, E-Mail (`latex_source/ejpe.tex`, `latex_source/title_page.tex`), Ort und Datum (`latex_source/cover_letter.tex`), Repository-Link (`latex_source/backmatter.tex`).
2. Einreichung über „Submit your article“ auf der [Zeitschriftenseite](https://www.sciencedirect.com/journal/european-journal-of-political-economy).
3. Hochladen aus `manuscript/submission/ejpe/`:
   - Manuskript: alle Dateien aus `latex_source/` (LaTeX-Quelle ist Pflicht, ein PDF allein reicht nicht) und zur Ansicht `manuscript.pdf`,
   - Abbildungen einzeln: `latex_source/figures/`,
   - `highlights.pdf` bzw. `highlights.tex` (Dateiname muss „highlights“ enthalten),
   - `title_page.pdf`, `cover_letter.pdf`.
4. Interessenkonflikte: das Elsevier-Formular („declarations tool“) im System ausfüllen; es erzeugt selbst eine Word-Datei. Text dafür in `declarations.pdf`.
5. KI-Erklärung steht am Ende des Manuskripts; Wortlaut prüfen.
