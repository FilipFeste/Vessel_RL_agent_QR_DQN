# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 36.431, 1: 30.933, 2: 27.629, 3: 89.179, 4: 24.896}); 50 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.66 | 0.34 | -33.9 | 3.4 | 83 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.02 | 0.92 | -56.8 | 55.6 | 128 | nan | nan | nan |
| train | QR-DQN ensemble | 0.08 | 0.90 | 82.9 | 13.3 | 143 | 34.220 | 39.019 | 30.391 |
| test_ale | LOS-PID | 0.84 | 0.16 | -100.5 | 3.7 | 76 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.04 | 0.92 | -130.1 | 67.4 | 121 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.04 | 0.92 | 58.8 | 16.2 | 137 | 39.527 | 45.905 | 34.924 |
| test_ale | QR-DQN seed 0 | 0.02 | 0.94 | 62.1 | 16.9 | 153 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.02 | 0.94 | 59.5 | 19.4 | 158 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.06 | 0.94 | 63.2 | 13.7 | 132 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.08 | 0.90 | 25.6 | 17.2 | 118 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.04 | 0.92 | 55.8 | 17.7 | 136 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 220.1 | 1.6 | nan | 1.562 | 5.537 | 5.511 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 217.2 | 1.8 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 221.8 | 1.4 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 220.1 | 1.5 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 213.3 | 2.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 217.5 | 1.9 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -148.1 | 3.7 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -159.0 | 76.1 | 120 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.00 | 1.00 | 39.1 | 17.9 | 123 | 37.035 | 41.629 | 30.988 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -145.7 | 3.8 | 69 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -147.3 | 73.1 | 118 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.00 | 1.00 | 77.3 | 12.3 | 128 | 37.987 | 47.344 | 35.144 |
| epi_speed4 | LOS-PID | 0.94 | 0.06 | -128.0 | 4.0 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -129.2 | 69.2 | 118 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.00 | 1.00 | 102.3 | 10.1 | 129 | 39.966 | 53.532 | 39.811 |
| epi_speed5 | LOS-PID | 0.96 | 0.04 | -127.2 | 3.5 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -130.6 | 73.6 | 118 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.00 | 1.00 | 127.0 | 8.6 | 135 | 43.118 | 59.914 | 44.784 |
| epi_speed6 | LOS-PID | 0.92 | 0.08 | -114.4 | 3.5 | 70 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -119.8 | 70.2 | 119 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.00 | 1.00 | 137.4 | 9.0 | 146 | 47.204 | 66.898 | 50.202 |
| epi_speed8 | LOS-PID | 0.92 | 0.08 | -108.8 | 3.4 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.98 | -109.5 | 70.3 | 118 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.34 | 0.66 | -20.5 | 27.3 | 107 | 59.838 | 73.600 | 55.802 |
| epi_speed10 | LOS-PID | 0.92 | 0.08 | -104.2 | 3.4 | 69 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | -101.3 | 70.7 | 115 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.30 | 0.70 | -56.4 | 42.8 | 97 | 64.308 | 77.859 | 58.515 |
| epi_speed10 | QR-DQN seed 0 | 0.44 | 0.56 | -85.9 | 35.8 | 95 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.24 | 0.74 | -103.7 | 59.5 | 109 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.22 | 0.78 | 30.9 | 18.5 | 107 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.28 | 0.42 | -76.2 | 72.1 | 194 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.08 | 0.86 | -31.2 | 41.2 | 134 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 45.472 | 26.325 |
| -105 | 44.692 | 27.344 |
| -95 | 43.328 | 28.217 |
| -85 | 41.428 | 28.619 |
| -75 | 38.973 | 29.667 |
| -65 | 36.999 | 32.501 |
| -55 | 35.993 | 36.057 |
| -45 | 34.243 | 37.695 |
| -35 | 33.158 | 41.281 |
| -25 | 32.089 | 44.739 |
| -15 | 32.190 | 47.403 |
| -5 | 32.920 | 49.226 |
| +5 | 31.631 | 48.960 |
| +15 | 30.417 | 48.843 |
| +25 | 30.023 | 49.959 |
| +35 | 29.328 | 49.864 |
| +45 | 30.275 | 51.276 |
| +55 | 32.024 | 53.557 |
| +65 | 33.457 | 55.002 |
| +75 | 35.274 | 56.872 |
| +85 | 37.703 | 59.418 |
| +95 | 40.091 | 61.727 |
| +105 | 42.091 | 63.791 |
| +115 | 45.242 | 67.519 |

No-target reference: ale 1.562, epi 5.537.

## Test 2: calibration (40 states x 25 rollouts)

Empirical std of discounted return: mean 38.06 (range 0.00-107.74). Predicted aleatoric std: mean 42.117; epistemic: mean 33.880. Spearman(emp, ale) = 0.28; Spearman(emp, epi) = -0.24.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.00 | 17.9 | 37.035 | 41.629 | 30.988 |
| 3 | 0.00 | 12.3 | 37.987 | 47.344 | 35.144 |
| 4 | 0.00 | 10.1 | 39.966 | 53.532 | 39.811 |
| 5 | 0.00 | 8.6 | 43.118 | 59.914 | 44.784 |
| 6 | 0.00 | 9.0 | 47.204 | 66.898 | 50.202 |
| 8 | 0.34 | 27.3 | 59.838 | 73.600 | 55.802 |
| 10 | 0.30 | 42.8 | 64.308 | 77.859 | 58.515 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=34) mean max 101.455; no collision (n=366) mean max 66.346
- epi: collisions (n=34) mean max 85.793; no collision (n=366) mean max 90.457
