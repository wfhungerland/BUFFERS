# Panel counterfactual for Germany

## IMF core liberalisation, country + decade FE, 1973-2013

Coefficients (pp): du3 -1.75 (1.14); cov_l -0.19 (0.14); du3:cov_l +0.04 (0.01); fr_l -0.24 (0.14)
Germany 2004: coverage 68 %, fringe vote 4.0 %; German years in sample since 2005: 9 (2005-2013)
Effect of 1 pp rise in unemployment at coverage 85 %: +1.24 pp; at 55 %: +0.19 pp
Fitted German liberalisation-years since 2005 (actual): 0.94; observed 1
Reduction in expected liberalisation-years caused by coverage and fringe changes since 2004: -0.01 (90 % interval -0.21 to 0.18); of which coverage -0.14, fringe 0.12
Expected with 2004 coverage and fringe: 0.93

## IMF core liberalisation, country + year FE, 1973-2013

Coefficients (pp): du3 -1.52 (1.53); cov_l -0.19 (0.13); du3:cov_l +0.03 (0.02); fr_l -0.22 (0.16)
Germany 2004: coverage 68 %, fringe vote 4.0 %; German years in sample since 2005: 9 (2005-2013)
Effect of 1 pp rise in unemployment at coverage 85 %: +1.41 pp; at 55 %: +0.38 pp
Fitted German liberalisation-years since 2005 (actual): 0.93; observed 1
Reduction in expected liberalisation-years caused by coverage and fringe changes since 2004: -0.02 (90 % interval -0.20 to 0.16); of which coverage -0.13, fringe 0.11
Expected with 2004 coverage and fringe: 0.91

## OECD index falls > 0.05, country + decade FE, 1986-2020

Coefficients (pp): du3 -0.73 (0.53); cov_l -0.13 (0.07); du3:cov_l +0.03 (0.01); fr_l -0.33 (0.05)
Germany 2004: coverage 68 %, fringe vote 4.0 %; German years in sample since 2005: 15 (2005-2019)
Effect of 1 pp rise in unemployment at coverage 85 %: +2.08 pp; at 55 %: +1.09 pp
Fitted German liberalisation-years since 2005 (actual): 0.07; observed 0
Reduction in expected liberalisation-years caused by coverage and fringe changes since 2004: 0.20 (90 % interval 0.09 to 0.31); of which coverage -0.21, fringe 0.41
Expected with 2004 coverage and fringe: 0.27

## OECD index falls > 0.05, country + year FE, 1986-2020

Coefficients (pp): du3 -0.89 (0.96); cov_l -0.12 (0.07); du3:cov_l +0.03 (0.01); fr_l -0.31 (0.05)
Germany 2004: coverage 68 %, fringe vote 4.0 %; German years in sample since 2005: 15 (2005-2019)
Effect of 1 pp rise in unemployment at coverage 85 %: +1.70 pp; at 55 %: +0.78 pp
Fitted German liberalisation-years since 2005 (actual): 0.19; observed 0
Reduction in expected liberalisation-years caused by coverage and fringe changes since 2004: 0.18 (90 % interval 0.08 to 0.28); of which coverage -0.19, fringe 0.38
Expected with 2004 coverage and fringe: 0.37

## Backlash and pre-emption

- imf_core_lib -> change in fringe vote share over the next four years: +1.61 pp (0.96), N 817
- epl_fall -> change in fringe vote share over the next four years: +2.20 pp (1.49), N 646
- imf_core_lib ~ du3 + fringe + liberalisation in previous 3 years (country + year FE): fringe -0.28 (0.08) pp
- epl_fall ~ du3 + fringe + liberalisation in previous 3 years (country + year FE): fringe -0.44 (0.09) pp

## Calibration: panel fringe effect applied to the German annual model (back-of-envelope)

German radical-left plus radical-right vote share: 2004 5.0 %, mean 2005-26 17.2 %, 2025 34.6 %
Expected core-cut years 2005-26, unemployment model: 4.74; observed 1
- IMF indicator (-0.24 pp, mean 6.1 %): logit slope -0.042 per point; expected 3.16; share of remaining gap closed 0.42
- OECD index (-0.31 pp, mean 4.1 %): logit slope -0.079 per point; expected 2.25; share of remaining gap closed 0.67
