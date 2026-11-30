# xc_reforms: cross-country labour-market reform and institution data

File: `coding/xc_reforms.csv` (tidy long format; 29,468 rows).
Columns: `country` (ISO3; `OECD` = OECD aggregate where the OECD supplies one), `year`, `variable`, `value`, `source`, `confirmed`.
Raw downloads: `data/raw/xc/` (not checked in). Build script: `data/raw/xc/_build/xc_reforms_build.py`.
Downloaded 2026-11-30. Nothing was imputed, interpolated or hand-coded. Every value is copied from a downloaded file.

`confirmed`:
- `yes`: copied directly from the official distribution (OECD SDMX API, or the CWEP Dataverse deposit by the dataset's authors).
- `secondary_copy`: copied directly from a replication file that the dataset's own authors (Duval, Furceri) published. It was not checked against the original IMF file, because imf.org and journaldata.zbw.eu are blocked.

## Coverage by variable

| variable(s) | countries | years | notes |
|---|---|---|---|
| `imf_reform_epl_regular`, `imf_reform_epl_temporary`, `imf_reform_ub_overall`, `imf_reform_ub_replacement_rate` | 26 | 1970-2013 | -1/0/+1 |
| `oecd_epl_{ov,r,t,cd}_v{1..4}` | up to 73 | 1985-2025 | 0-6 scale |
| `oecd_grr_summary` | 29 | 1961-2005 | odd years only |
| `oecd_nrr_single_aw67_{m2,m12,m60}_{no_sa_hb,with_sa_hb}` | 42 | 2001-2025 | % |
| `cwed_ue_*` (7 variables) | 33 (generosity score: 23) | 1970-2020 | |

All 21 core countries (AUS AUT BEL CAN CHE DEU DNK ESP FIN FRA GBR GRC IRL ITA JPN NLD NOR NZL PRT SWE USA) appear in every source.

## Sources and definitions

1. **IMF narrative database of major reforms** (Duval, Furceri, Hu, Jalles and Nguyen 2018, IMF WP/18/19), the database used in Duval, Furceri and Miethe (2021, JAE).
   - Obtained via the Ciminelli, Duval and Furceri (2022, REStat 104(6)) replication deposit on Harvard Dataverse, doi:10.7910/DVN/JCP8CM (CC0), file `Dataset country.tab`.
   - Variable labels in the file: "EPL reform variable, regular/temporary contracts (Duval et al. 2018)", "Unemployment benefits--overall", "Unemployment benefits--replacement rates".
   - The 26 countries are AUS AUT BEL CAN CHE CZE DEU DNK ESP FIN FRA GBR GRC IRL ISL ITA JPN KOR LUX NLD NOR NZL PRT SVK SWE USA. IMF IFS codes were mapped to ISO3.
   - Coding: -1 = tightening (reversal), 0 = status quo, +1 = liberalising reform. This is per the authors' AEA 2019 slides; the WP itself could not be opened because imf.org is blocked.
   - Event counts (+1 / -1):
     - EPL regular: 34 / 16
     - EPL temporary: 36 / 13
     - UB overall: 28 / 25
     - UB replacement rate: 16 / 16
   - The EPL variables are identical in the deposit's strikes file (1,104 rows, 0 mismatches).
   - Caveats:
     - The UB "overall" variable combines replacement-rate and duration reforms. A separate duration series is not in the deposit.
     - Dates look like the year of implementation or effect. For example, ESP's 2012 reform appears in 2013 and DEU's Hartz IV in 2005.
     - DEU 2004 EPL-regular is coded -1. That is surprising, because the 2004 change raised the small-firm threshold. This has not been checked against WP/18/19.
2. **OECD EPL indicators**, SDMX `OECD.ELS.JAI:DSD_EPL@DF_EPL(1.0)`, all countries, years and versions.
   - Measures: `ov` = overall, `r` = regular contracts (individual dismissal), `t` = temporary contracts, `cd` = additional provisions for collective dismissals.
   - Versions: v1 from 1985, v2 from 1998, v3 from 2008, v4 (2020 methodology) from 2013.
   - Values across versions are not comparable.
3. **OECD gross replacement rate summary measure**: SDMX `DSD_TAXBEN_HGRR@DF_HGRR` (GUBL, % of previous gross earnings), 1961-2005, odd years only.
4. **OECD net replacement rates in unemployment**: SDMX `DSD_TAXBEN_NRR@DF_NRR` (NHIDU, % of previous net household income).
   - Only one case is extracted: single person, no children, previous earnings 67% of the average wage.
   - Months of unemployment: 2, 12 and 60.
   - Two variants: without social assistance and housing benefit (`no_sa_hb`), and with both (`with_sa_hb`).
   - Other cases are in `data/raw/xc/oecd_nrr.csv.gz`: couples, 100% AW or minimum-wage earnings, and months 1-60.
5. **CWEP Global 2022_12** (Comparative Welfare Entitlements Project, the successor to CWED 2; Scruggs et al.), Harvard Dataverse doi:10.7910/DVN/HAJU6U (CC0). Variables:
   - Unemployment replacement rate: single at 100% of production-worker wage, and one-earner couple with 2 children (share, 0-1).
   - Qualifying weeks (40/20 profile).
   - Benefit duration in weeks (40/20 profile).
   - Waiting days.
   - Coverage (share of the labour force).
   - UE generosity score.
   - Caveat: duration = 999 for AUS, NZL and BEL (and DNK 1976-77). This appears to be a code for unlimited duration, not a real number of weeks.

## Not obtained

- **Duval, Furceri and Miethe (2021) JAE archive file** (`dfm-data.csv`, journaldata.zbw.eu): the host is blocked by the proxy and absent from the Wayback Machine.
- **Alesina, Furceri, Ostry, Papageorgiou and Quinn** (90 countries, 1973-2014): no public copy was found on Dataverse, Zenodo (including the `jeea_replication` community) or GitHub. openICPSR and imf.org are blocked.
- **LABREF**: the EC hosts (employment-social-affairs.ec.europa.eu, webgate.ec.europa.eu) and the b2share mirror are blocked.
- **Older CWED 2 release**: not downloaded, because CWEP 2022 supersedes it.
