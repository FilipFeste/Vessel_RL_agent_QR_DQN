# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2] (value-scale check: {0: 57.443, 1: 58.085, 2: 60.724}); 15 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.60 | 0.40 | -12.0 | 3.7 | 89 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.00 | 0.93 | -17.5 | 54.1 | 126 | nan | nan | nan |
| train | QR-DQN ensemble | 0.20 | 0.67 | 23.0 | 21.6 | 131 | 31.946 | 17.967 | 17.116 |
| test_ale | LOS-PID | 0.80 | 0.20 | -92.8 | 4.1 | 77 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.07 | 0.93 | -118.3 | 58.0 | 120 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.07 | 0.93 | -2.9 | 26.5 | 116 | 31.155 | 16.848 | 15.507 |
| test_ale | QR-DQN seed 0 | 0.07 | 0.93 | 63.7 | 11.5 | 127 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.27 | 0.47 | -70.0 | 44.8 | 148 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.13 | 0.87 | -38.2 | 31.0 | 120 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 208.8 | 2.8 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 208.8 | 2.8 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 179.8 | 6.7 | nan | 5.161 | 14.437 | 14.392 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 182.1 | 6.3 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 200.4 | 4.1 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 188.1 | 5.7 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -150.8 | 4.2 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -157.8 | 74.0 | 119 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.00 | 1.00 | -35.9 | 36.8 | 107 | 26.544 | 16.380 | 14.844 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -147.7 | 4.3 | 70 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -148.3 | 73.7 | 117 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.00 | 1.00 | -11.8 | 34.9 | 116 | 27.458 | 15.677 | 13.956 |
| epi_speed4 | LOS-PID | 1.00 | 0.00 | -143.5 | 3.9 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -136.6 | 70.1 | 118 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.27 | 0.73 | 2.4 | 11.6 | 85 | 38.440 | 18.156 | 16.587 |
| epi_speed5 | LOS-PID | 1.00 | 0.00 | -137.6 | 3.4 | 69 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -133.8 | 72.6 | 114 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.13 | 0.87 | 46.9 | 13.1 | 103 | 31.960 | 18.604 | 16.522 |
| epi_speed6 | LOS-PID | 0.87 | 0.13 | -99.7 | 3.6 | 70 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -110.4 | 65.2 | 118 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.00 | 0.67 | 54.9 | 38.4 | 287 | 38.117 | 25.010 | 23.204 |
| epi_speed8 | LOS-PID | 1.00 | 0.00 | -132.9 | 3.4 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.93 | -101.0 | 64.6 | 118 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.00 | 0.40 | 13.7 | 61.1 | 453 | 47.047 | 28.395 | 26.875 |
| epi_speed10 | LOS-PID | 0.80 | 0.20 | -68.9 | 3.1 | 72 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.93 | -88.0 | 61.6 | 118 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.00 | 0.13 | -23.5 | 79.3 | 592 | 51.817 | 29.481 | 28.163 |
| epi_speed10 | QR-DQN seed 0 | 0.00 | 1.00 | -14.3 | 43.1 | 162 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.00 | 0.00 | -38.1 | 86.8 | 639 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.00 | 0.00 | -38.1 | 86.8 | 639 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 58.389 | 27.694 |
| -105 | 55.350 | 25.944 |
| -95 | 52.101 | 27.439 |
| -85 | 52.783 | 32.558 |
| -75 | 50.166 | 28.036 |
| -65 | 46.147 | 25.688 |
| -55 | 41.496 | 21.891 |
| -45 | 39.482 | 20.974 |
| -35 | 37.605 | 20.202 |
| -25 | 37.475 | 20.164 |
| -15 | 35.381 | 18.388 |
| -5 | 32.562 | 15.437 |
| +5 | 25.783 | 12.781 |
| +15 | 14.760 | 7.920 |
| +25 | 9.515 | 6.516 |
| +35 | 7.571 | 6.111 |
| +45 | 6.746 | 5.958 |
| +55 | 6.741 | 5.902 |
| +65 | 6.837 | 6.035 |
| +75 | 7.027 | 6.191 |
| +85 | 7.330 | 6.445 |
| +95 | 7.825 | 6.975 |
| +105 | 8.327 | 7.543 |
| +115 | 9.375 | 9.175 |

No-target reference: ale 5.161, epi 14.437.

## Test 2: calibration (15 states x 20 rollouts)

Empirical std of discounted return: mean 30.38 (range 0.00-110.79). Predicted aleatoric std: mean 47.564; epistemic: mean 21.047. Spearman(emp, ale) = 0.51; Spearman(emp, epi) = 0.45.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.00 | 36.8 | 26.544 | 16.380 | 14.844 |
| 3 | 0.00 | 34.9 | 27.458 | 15.677 | 13.956 |
| 4 | 0.27 | 11.6 | 38.440 | 18.156 | 16.587 |
| 5 | 0.13 | 13.1 | 31.960 | 18.604 | 16.522 |
| 6 | 0.00 | 38.4 | 38.117 | 25.010 | 23.204 |
| 8 | 0.00 | 61.1 | 47.047 | 28.395 | 26.875 |
| 10 | 0.00 | 79.3 | 51.817 | 29.481 | 28.163 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=7) mean max 87.663; no collision (n=113) mean max 82.438
- epi: collisions (n=7) mean max 44.929; no collision (n=113) mean max 45.598
