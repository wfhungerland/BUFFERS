# Insider fear (Politbarometer, employed respondents, 1989-2024)

Share of employed respondents saying their own job is at risk (%), selected years:

- 1993: all employed 26.0; union members 34.5; non-members 22.2; unemployment 9.8
- 1997: all employed 23.2; union members 25.9; non-members 22.4; unemployment 12.7
- 2003: all employed 23.2; union members 24.1; non-members 23.1; unemployment 11.6
- 2005: all employed 23.7; union members 23.0; non-members 23.9; unemployment 13.0
- 2008: all employed 19.1; union members 18.9; non-members 19.1; unemployment 8.7
- 2009: all employed 20.1; union members 20.7; non-members 20.0; unemployment 9.1
- 2015: all employed 11.6; union members 12.4; non-members 11.5; unemployment 7.1
- 2019: all employed 9.7; union members 12.5; non-members 9.1; unemployment 5.5
- 2023: all employed 10.0; union members 10.6; non-members 9.9; unemployment 6.2
- 2024: all employed 12.7; union members 13.7; non-members 12.5; unemployment 6.5

## OLS of fear on unemployment (HAC s.e., 2 lags)

- fear_employed ~ u: u +1.39 (0.74); N 36, R2 0.09
- fear_employed ~ u + du1: u +1.42 (0.68); du1 -0.36 (2.08); N 36, R2 0.10
- fear_employed ~ u + du3: u +1.54 (0.66); du3 -0.45 (0.93); N 36, R2 0.10
- fear_union ~ u: u +1.84 (0.72); N 36, R2 0.12
- fear_union ~ u + du1: u +1.82 (0.64); du1 +0.32 (2.72); N 36, R2 0.12
- fear_union ~ u + du3: u +1.69 (0.68); du3 +0.48 (1.10); N 36, R2 0.13
- uprob_employed_union ~ u: u +13.47 (0.59); N 36, R2 0.96
- uprob_employed_union ~ u + du1: u +13.52 (0.55); du1 -0.66 (1.39); N 36, R2 0.96
- uprob_employed_union ~ u + du3: u +13.65 (0.53); du3 -0.56 (1.01); N 36, R2 0.96
- uprob_employed_nonunion ~ u: u +12.79 (0.55); N 36, R2 0.95
- uprob_employed_nonunion ~ u + du1: u +12.88 (0.53); du1 -1.19 (0.98); N 36, R2 0.95
- uprob_employed_nonunion ~ u + du3: u +13.14 (0.46); du3 -1.05 (0.79); N 36, R2 0.95

## Core cuts and lagged fear (Firth logit, 1990-2024)

- fear_lag +0.030 (0.036) (N 35, cut years 8)
- dfear2 -0.086 (0.062) (N 33, cut years 8)
- du3 +0.509 (0.275); fear_lag +0.032 (0.039) (N 35, cut years 8)
