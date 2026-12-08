# Replication package

Hungerland, W.-F. (2026). *The defeated enemy: Unemployment and cuts to labour protection in Germany, 1968–2026.* Manuscript submitted to the European Journal of Political Economy.

Archived on Zenodo: [https://doi.org/10.5281/zenodo.24695079](https://doi.org/10.5281/zenodo.24695079) (all versions).

This repository contains the legislative coding, all derived series used in the paper, the analysis and plotting scripts, and the LaTeX source. Raw third-party data are not redistributed; section 2 lists where to obtain them.

## 1. What is in the repository

| Folder | Content |
|---|---|
| `coding/` | Year-by-year coding of 168 German federal laws, 1965–2026 (`reform_coding_v3.yaml`), protocol (`reform_coding_v3_protocol.md`), second coding (`reform_coding_v3_coder2.csv`), blind human check sheet (`human_check_sheet.csv`), annual German series (fiscal, politics, unemployment-insurance fund), OECD panel (`xc_panel.csv`, `xc_reforms.csv`). Every value carries its source. |
| `results/` | Output of every script (Markdown tables and CSV aggregates). Survey results are aggregates only. |
| `scripts/` | Python scripts, listed in section 3. |
| `figures/` | Figures as PDF and PNG. |
| `latex/` | Paper source (`ejpe.tex`; text in `body.tex`, `appendix.tex`, `abstract.tex`). |

## 2. Raw data

The Federal Employment Agency's *Arbeitslosigkeit im Zeitverlauf* (product ID 562, annual and monthly registered unemployment, West Germany from 1950, Germany from 1991; reporting month October 2026, [https://statistik.arbeitsagentur.de](https://statistik.arbeitsagentur.de)) is included as `sources/ba_arbeitslosigkeit_im_zeitverlauf_2026-10.xlsx`; the BA terms permit redistribution with attribution. All other raw data go under `data/raw/` (not tracked):

| File or folder | Source | Used by |
|---|---|---|
| `gesis/ZA2391_v17-0-0.dta` | Forschungsgruppe Wahlen, Politbarometer 1977–2024 (Partielle Kumulation), GESIS ZA2391, version 17.0.0, doi:10.4232/1.14611. **Restricted: register with GESIS and download yourself; the file may not be redistributed.** | `politbarometer.py`, `insider_fear.py` |
| `cppbt/` | Fobbe, S., Corpus der Plenarprotokolle des Deutschen Bundestages (CPP-BT), version 2026-09-19, Zenodo, doi:10.5281/zenodo.22844952 (text files) | `plenum_*.py` |
| `ba_flows/` | Federal Employment Agency, *Chancen und Risiken am Arbeitsmarkt nach Personengruppen* (December 2025) | `flows_groups.py` |
| AMECO, OECD Economic Outlook, Eurostat | Downloaded automatically by `okun_gap.py`, `okun_episodes_intl.py`, `employment_split.py` | |

The OECD panel in `coding/` was compiled from the IMF reform database (Duval et al. 2018, via the replication deposit of Ciminelli, Duval and Furceri 2022, Harvard Dataverse doi:10.7910/DVN/JCP8CM), the OECD employment-protection indicators, the Comparative Welfare Entitlements Project (Scruggs et al. 2022, doi:10.7910/DVN/HAJU6U), AMECO, CPDS and ParlGov. Please cite these sources when reusing the files.

## 3. Running

Python 3.11 or later with numpy, pandas, statsmodels, matplotlib, openpyxl, pyyaml. Run from the repository root:

```bash
bash run_all.sh
```

| Step | Script | Paper |
|---|---|---|
| 1 | `okun_gap.py`, `okun_episodes_intl.py`, `okun_inference.py`, `okun_hours.py`, `employment_split.py`, `flows_groups.py` | Section 6, appendix B |
| 2 | `reform_v3.py` | Tables 1–2, specification curve, out-of-sample prediction |
| 3 | `reform_controls.py` | Political controls (appendix B) |
| 4 | `revisions.py` | Fund balance, placebo, window choice, share explained, OECD programme countries |
| 5 | `timing_monthly.py` and `timing_monthly.py extras` | Figure 2, monthly model, bootstrap interval |
| 6 | `xc_analysis.py`, `xc_defeat.py`, `saturation.py`, `review_round7.py` | Table 3, figure 3, appendix table on the defeat of unemployment, unemployment peaks, wild bootstrap, leave-one-cluster-out, fund financing, section 8 |
| 7 | `politbarometer.py`, `insider_fear.py` (need GESIS file) | Figures 4–5, insider test |
| 8 | `plenum_attention.py`, `plenum_topics.py`, `plenum_breaks.py`, `plenum_kwic.py` (need CPP-BT) | Figure 6, appendix C |
| 9 | `figures_mw.py` | All other figures (black and white, style in `mw_style.py`) |
| 10 | `fetch_comtrade.py` (optional, refreshes `coding/china_imports.csv`), `fetch_comtrade_hs2.py` (HS chapters, World Bank GDP), `trade_tests.py`, `trade_iv.py`, `kkk_round3.py`, `kkk_round4.py`, `kkk_round5.py`, `kkk_round6.py` | Trade channel, reversion checks, table of primary tests |
| 11 | `human_check.py score` | Agreement with the blind human coder (once the sheet is filled in) |

Then build the paper: `cd latex && pdflatex ejpe && bibtex ejpe && pdflatex ejpe && pdflatex ejpe`.

## 4. Use of AI tools

The data collection, both legislative codings, the scripts and drafts of the text were prepared with an AI assistant (Claude, Anthropic) under the author's direction; see the declaration in the paper. The author reviewed the results and is responsible for them.

## 5. Licence

Coding, derived series and code: CC BY 4.0. Third-party data remain under their own terms.
