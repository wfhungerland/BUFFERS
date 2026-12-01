# Referee round 3

## 1. Election design by outcome (pp per pp of radical-right gain)

- IMF core (EPL regular or UB): -0.98 (0.23); mean 5.8 %; windows 291, obs 1543
- IMF: EPL regular contracts: -0.53 (0.24); mean 3.4 %; windows 291, obs 1543
- IMF: unemployment benefits: -0.45 (0.25); mean 2.5 %; windows 291, obs 1543
- OECD index falls > 0.05: -0.76 (0.25); mean 4.5 %; windows 232, obs 1235
- CWEP benefit replacement rate falls: -0.31 (0.19); mean 8.7 %; windows 311, obs 1710
- CWEP pension replacement rate falls: +0.38 (0.31); mean 10.5 %; windows 308, obs 1701
- CWEP sick-pay replacement rate falls: +0.08 (0.36); mean 8.1 %; windows 284, obs 1567

## 2. Government controls

- IMF core, + left cabinet share (yearly): -1.04 (0.24), obs 1538
- IMF core, without windows after which the radical right joined or supported government: -0.93 (0.29), windows 278
- OECD index falls, + left cabinet share (yearly): -0.78 (0.24), obs 1235
- OECD index falls, without windows after which the radical right joined or supported government: -0.78 (0.35), windows 216

## 3. Primary tests of the ten testable candidates

| Candidate | p | Holm | Benjamini-Hochberg |
|---|---|---|---|
| Low unemployment (monthly predetermined logit) | 0.002 | 0.016 | 0.009 |
| Post-Hartz correction (share of cutting laws after 2005) | 0.012 | 0.085 | 0.030 |
| Radical right (election design, OECD index, randomisation inference) | 0.010 | 0.080 | 0.030 |
| Bargaining coverage (OECD index interaction) | 0.000 | 0.003 | 0.003 |
| Labour scarcity (German annual model) | 0.439 | 1.000 | 0.732 |
| Shift to the margin (Fisher test of margin-cut years) | 0.783 | 1.000 | 0.870 |
| Left Party veto (radical-left share, panel) | 0.769 | 1.000 | 0.870 |
| Fiscal space (r - g, German annual model) | 0.617 | 1.000 | 0.870 |
| Coordinated-market equilibrium (CME minus LME interaction, OECD index) | 0.976 | 1.000 | 0.976 |
| Trade compensation (3-year rise in China import share, IMF indicator; scripts/trade_tests.py) | 0.020 | 0.119 | 0.040 |
