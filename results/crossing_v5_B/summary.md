# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [5, 6, 7, 8, 9] (value-scale check: {5: 36.054, 6: 35.968, 7: 47.631, 8: 39.107, 9: 42.698}); 50 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.66 | 0.34 | -33.9 | 3.4 | 83 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.02 | 0.92 | -56.8 | 55.6 | 128 | nan | nan | nan |
| train | QR-DQN ensemble | 0.20 | 0.72 | 35.0 | 14.3 | 113 | 33.541 | 33.461 | 32.827 |
| test_ale | LOS-PID | 0.84 | 0.16 | -100.5 | 3.7 | 76 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.04 | 0.92 | -130.1 | 67.4 | 121 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.24 | 0.72 | -5.4 | 15.0 | 106 | 37.607 | 29.794 | 29.143 |
| test_ale | QR-DQN seed 5 | 0.16 | 0.84 | 16.2 | 15.9 | 124 | nan | nan | nan |
| test_ale | QR-DQN seed 6 | 0.38 | 0.58 | -30.5 | 16.4 | 111 | nan | nan | nan |
| test_ale | QR-DQN seed 7 | 0.08 | 0.92 | 19.1 | 18.8 | 118 | nan | nan | nan |
| test_ale | QR-DQN seed 8 | 0.16 | 0.80 | 6.0 | 18.9 | 115 | nan | nan | nan |
| test_ale | QR-DQN seed 9 | 0.50 | 0.50 | -95.0 | 20.3 | 93 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 198.3 | 4.4 | nan | 5.359 | 46.511 | 46.404 |
| no_target | QR-DQN seed 5 | 0.00 | 1.00 | 212.3 | 2.4 | nan | nan | nan | nan |
| no_target | QR-DQN seed 6 | 0.00 | 1.00 | 185.8 | 5.9 | nan | nan | nan | nan |
| no_target | QR-DQN seed 7 | 0.00 | 1.00 | 193.4 | 5.0 | nan | nan | nan | nan |
| no_target | QR-DQN seed 8 | 0.00 | 1.00 | 200.3 | 4.2 | nan | nan | nan | nan |
| no_target | QR-DQN seed 9 | 0.00 | 1.00 | 200.7 | 4.0 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -148.1 | 3.7 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -159.0 | 76.1 | 120 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.40 | 0.60 | -53.7 | 12.3 | 81 | 44.040 | 27.895 | 27.134 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -145.7 | 3.8 | 69 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -147.3 | 73.1 | 118 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.24 | 0.76 | 6.3 | 10.6 | 84 | 36.850 | 28.281 | 27.812 |
| epi_speed4 | LOS-PID | 0.94 | 0.06 | -128.0 | 4.0 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -129.2 | 69.2 | 118 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.22 | 0.78 | 27.9 | 10.3 | 91 | 32.958 | 29.386 | 28.980 |
| epi_speed5 | LOS-PID | 0.96 | 0.04 | -127.2 | 3.5 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -130.6 | 73.6 | 118 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.18 | 0.82 | 45.3 | 11.1 | 94 | 30.647 | 30.919 | 30.456 |
| epi_speed6 | LOS-PID | 0.92 | 0.08 | -114.4 | 3.5 | 70 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -119.8 | 70.2 | 119 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.12 | 0.88 | 72.0 | 11.7 | 106 | 27.124 | 32.748 | 32.189 |
| epi_speed8 | LOS-PID | 0.92 | 0.08 | -108.8 | 3.4 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.98 | -109.5 | 70.3 | 118 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.12 | 0.88 | 80.0 | 12.4 | 113 | 25.602 | 38.087 | 37.243 |
| epi_speed10 | LOS-PID | 0.92 | 0.08 | -104.2 | 3.4 | 69 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | -101.3 | 70.7 | 115 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.08 | 0.92 | 88.5 | 13.6 | 114 | 23.812 | 43.263 | 42.200 |
| epi_speed10 | QR-DQN seed 5 | 0.14 | 0.86 | 83.4 | 10.9 | 112 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 6 | 0.00 | 1.00 | 52.6 | 31.9 | 189 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 7 | 0.00 | 1.00 | 62.0 | 20.0 | 139 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 8 | 0.00 | 1.00 | 87.3 | 16.6 | 144 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 9 | 0.46 | 0.54 | -46.2 | 23.3 | 95 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 60.014 | 34.962 |
| -105 | 56.905 | 35.191 |
| -95 | 53.846 | 35.515 |
| -85 | 51.829 | 36.328 |
| -75 | 48.511 | 35.959 |
| -65 | 44.368 | 33.791 |
| -55 | 45.767 | 31.197 |
| -45 | 45.509 | 31.704 |
| -35 | 46.129 | 29.948 |
| -25 | 47.452 | 26.951 |
| -15 | 47.258 | 25.374 |
| -5 | 45.722 | 27.903 |
| +5 | 39.733 | 33.515 |
| +15 | 23.061 | 30.108 |
| +25 | 12.396 | 24.513 |
| +35 | 9.021 | 24.090 |
| +45 | 7.314 | 24.590 |
| +55 | 6.580 | 24.677 |
| +65 | 6.096 | 24.671 |
| +75 | 5.810 | 25.003 |
| +85 | 5.650 | 25.244 |
| +95 | 5.619 | 25.498 |
| +105 | 5.703 | 25.814 |
| +115 | 5.786 | 26.563 |

No-target reference: ale 5.359, epi 46.511.

## Test 2: calibration (40 states x 25 rollouts)

Empirical std of discounted return: mean 45.49 (range 0.00-124.37). Predicted aleatoric std: mean 51.712; epistemic: mean 32.064. Spearman(emp, ale) = 0.31; Spearman(emp, epi) = 0.15.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.40 | 12.3 | 44.040 | 27.895 | 27.134 |
| 3 | 0.24 | 10.6 | 36.850 | 28.281 | 27.812 |
| 4 | 0.22 | 10.3 | 32.958 | 29.386 | 28.980 |
| 5 | 0.18 | 11.1 | 30.647 | 30.919 | 30.456 |
| 6 | 0.12 | 11.7 | 27.124 | 32.748 | 32.189 |
| 8 | 0.12 | 12.4 | 25.602 | 38.087 | 37.243 |
| 10 | 0.08 | 13.6 | 23.812 | 43.263 | 42.200 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=80) mean max 82.580; no collision (n=320) mean max 75.461
- epi: collisions (n=80) mean max 47.762; no collision (n=320) mean max 57.013
