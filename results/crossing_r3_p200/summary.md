# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 2.642, 1: 3.316, 2: 5.498, 3: 2.957, 4: 2.035}); 20 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.60 | 0.40 | -38.2 | 5.2 | 74 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.00 | 0.80 | -2.4 | 31.3 | 126 | nan | nan | nan |
| train | QR-DQN ensemble | 0.65 | 0.35 | -11.2 | 2.1 | 71 | 0.571 | 10.365 | 10.358 |
| test_ale | LOS-PID | 0.80 | 0.20 | -100.9 | 5.5 | 82 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.00 | 0.75 | -25.0 | 34.7 | 113 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.75 | 0.25 | -55.0 | 2.4 | 79 | 0.671 | 9.940 | 9.930 |
| test_ale | QR-DQN seed 0 | 0.70 | 0.30 | -42.1 | 2.6 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.75 | 0.20 | -72.8 | 4.5 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.80 | 0.20 | -73.3 | 2.5 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.75 | 0.25 | -57.4 | 2.6 | 78 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.75 | 0.25 | -62.5 | 3.0 | 78 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 133.3 | 5.1 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 133.3 | 5.1 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 200.6 | 1.6 | nan | 0.281 | 12.704 | 12.703 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 201.2 | 1.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 208.9 | 1.2 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 204.4 | 1.5 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 192.0 | 2.0 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 191.5 | 2.0 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -163.5 | 6.0 | 70 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.05 | 0.60 | -81.3 | 46.8 | 101 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 1.00 | 0.00 | -140.1 | 2.7 | 70 | 0.771 | 8.819 | 8.802 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -153.2 | 5.4 | 70 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 0.85 | -40.4 | 34.4 | 108 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 1.00 | 0.00 | -131.1 | 2.3 | 70 | 0.677 | 9.129 | 9.118 |
| epi_speed4 | LOS-PID | 0.95 | 0.05 | -132.9 | 4.8 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.05 | 0.55 | -37.9 | 38.8 | 122 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 1.00 | 0.00 | -118.7 | 2.0 | 70 | 0.661 | 9.326 | 9.314 |
| epi_speed5 | LOS-PID | 0.85 | 0.15 | -101.0 | 4.8 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.05 | 0.55 | -27.1 | 37.0 | 128 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 1.00 | 0.00 | -115.1 | 1.9 | 69 | 0.572 | 9.464 | 9.459 |
| epi_speed6 | LOS-PID | 0.65 | 0.35 | -60.3 | 5.4 | 75 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 0.75 | -5.7 | 33.7 | 144 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.80 | 0.20 | -77.7 | 2.9 | 72 | 0.636 | 9.971 | 9.967 |
| epi_speed8 | LOS-PID | 0.95 | 0.05 | -133.0 | 5.2 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.60 | -3.9 | 32.6 | 159 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 1.00 | 0.00 | -122.3 | 2.5 | 68 | 0.568 | 9.234 | 9.232 |
| epi_speed10 | LOS-PID | 0.80 | 0.20 | -92.7 | 5.4 | 73 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | 31.1 | 21.2 | 146 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.85 | 0.15 | -83.8 | 2.9 | 71 | 0.657 | 10.307 | 10.303 |
| epi_speed10 | QR-DQN seed 0 | 0.85 | 0.15 | -102.0 | 5.5 | 71 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.85 | 0.10 | -114.9 | 5.8 | 71 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.80 | 0.10 | -137.4 | 15.6 | 120 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.90 | 0.10 | -105.5 | 3.7 | 70 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.90 | 0.10 | -102.4 | 3.3 | 71 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 0.472 | 10.183 |
| -105 | 0.488 | 10.422 |
| -95 | 0.430 | 9.912 |
| -85 | 0.468 | 9.736 |
| -75 | 0.466 | 9.554 |
| -65 | 0.525 | 9.461 |
| -55 | 0.572 | 9.069 |
| -45 | 0.649 | 8.819 |
| -35 | 0.755 | 8.627 |
| -25 | 0.843 | 8.803 |
| -15 | 0.892 | 9.327 |
| -5 | 0.900 | 10.039 |
| +5 | 0.763 | 11.910 |
| +15 | 0.666 | 13.249 |
| +25 | 0.626 | 13.845 |
| +35 | 0.590 | 14.125 |
| +45 | 0.591 | 14.293 |
| +55 | 0.582 | 14.421 |
| +65 | 0.577 | 14.540 |
| +75 | 0.601 | 14.707 |
| +85 | 0.623 | 14.965 |
| +95 | 0.634 | 15.100 |
| +105 | 0.634 | 15.097 |
| +115 | 0.629 | 14.754 |

No-target reference: ale 0.281, epi 12.704.

## Test 2: calibration (24 states x 25 rollouts)

Empirical std of discounted return: mean 23.51 (range 0.00-65.45). Predicted aleatoric std: mean 0.675; epistemic: mean 9.146. Spearman(emp, ale) = -0.53; Spearman(emp, epi) = -0.09.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 1.00 | 2.7 | 0.771 | 8.819 | 8.802 |
| 3 | 1.00 | 2.3 | 0.677 | 9.129 | 9.118 |
| 4 | 1.00 | 2.0 | 0.661 | 9.326 | 9.314 |
| 5 | 1.00 | 1.9 | 0.572 | 9.464 | 9.459 |
| 6 | 0.80 | 2.9 | 0.636 | 9.971 | 9.967 |
| 8 | 1.00 | 2.5 | 0.568 | 9.234 | 9.232 |
| 10 | 0.85 | 2.9 | 0.657 | 10.307 | 10.303 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=148) mean max 0.973; no collision (n=12) mean max 0.967
- epi: collisions (n=148) mean max 11.485; no collision (n=12) mean max 14.982
