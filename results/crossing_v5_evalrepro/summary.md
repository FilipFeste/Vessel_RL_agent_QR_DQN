# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 47.261, 1: 38.902, 2: 36.443, 3: 49.393, 4: 40.829}); 50 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.66 | 0.34 | -33.9 | 3.4 | 83 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.02 | 0.92 | -56.8 | 55.6 | 128 | nan | nan | nan |
| train | QR-DQN ensemble | 0.06 | 0.86 | 75.0 | 14.6 | 127 | 25.727 | 27.016 | 26.397 |
| test_ale | LOS-PID | 0.84 | 0.16 | -100.5 | 3.7 | 76 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.04 | 0.92 | -130.1 | 67.4 | 121 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.04 | 0.88 | 42.4 | 17.4 | 119 | 28.900 | 28.964 | 28.342 |
| test_ale | QR-DQN seed 0 | 0.10 | 0.88 | 39.9 | 15.8 | 124 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.04 | 0.92 | 51.6 | 16.5 | 123 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.04 | 0.86 | 34.0 | 17.2 | 114 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.10 | 0.90 | -32.4 | 36.0 | 137 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.02 | 0.88 | 45.0 | 17.9 | 119 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 212.0 | 2.8 | nan | 2.105 | 13.766 | 13.745 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 209.0 | 3.0 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 207.9 | 3.3 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 209.0 | 3.1 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 200.4 | 4.1 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 217.7 | 1.9 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -148.1 | 3.7 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -159.0 | 76.1 | 120 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.00 | 1.00 | 25.2 | 15.9 | 103 | 26.781 | 27.916 | 27.542 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -145.7 | 3.8 | 69 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -147.3 | 73.1 | 118 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.00 | 1.00 | 66.4 | 11.1 | 101 | 25.067 | 28.737 | 28.312 |
| epi_speed4 | LOS-PID | 0.94 | 0.06 | -128.0 | 4.0 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -129.2 | 69.2 | 118 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.00 | 1.00 | 96.8 | 8.6 | 102 | 23.757 | 31.250 | 30.680 |
| epi_speed5 | LOS-PID | 0.96 | 0.04 | -127.2 | 3.5 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -130.6 | 73.6 | 118 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.00 | 1.00 | 112.1 | 8.1 | 103 | 23.181 | 35.240 | 34.521 |
| epi_speed6 | LOS-PID | 0.92 | 0.08 | -114.4 | 3.5 | 70 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -119.8 | 70.2 | 119 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.02 | 0.98 | 116.3 | 9.2 | 115 | 22.182 | 40.036 | 39.226 |
| epi_speed8 | LOS-PID | 0.92 | 0.08 | -108.8 | 3.4 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.98 | -109.5 | 70.3 | 118 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.12 | 0.88 | 95.1 | 10.3 | 118 | 24.954 | 48.717 | 47.476 |
| epi_speed10 | LOS-PID | 0.92 | 0.08 | -104.2 | 3.4 | 69 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | -101.3 | 70.7 | 115 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.12 | 0.88 | 76.4 | 14.8 | 111 | 25.615 | 55.316 | 53.885 |
| epi_speed10 | QR-DQN seed 0 | 0.04 | 0.96 | 82.9 | 15.2 | 124 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.00 | 0.34 | -7.1 | 48.8 | 162 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.30 | 0.70 | -73.7 | 38.0 | 104 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.00 | 0.38 | -3.6 | 65.2 | 443 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.58 | 0.42 | -55.9 | 14.2 | 78 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 55.081 | 29.461 |
| -105 | 51.443 | 30.717 |
| -95 | 49.055 | 31.366 |
| -85 | 47.045 | 29.927 |
| -75 | 43.572 | 25.781 |
| -65 | 39.995 | 23.006 |
| -55 | 38.915 | 21.396 |
| -45 | 36.871 | 22.473 |
| -35 | 34.652 | 21.852 |
| -25 | 36.696 | 20.578 |
| -15 | 34.556 | 20.906 |
| -5 | 30.770 | 22.936 |
| +5 | 28.204 | 29.893 |
| +15 | 19.317 | 27.705 |
| +25 | 11.220 | 23.771 |
| +35 | 7.175 | 23.705 |
| +45 | 5.266 | 24.426 |
| +55 | 4.798 | 25.684 |
| +65 | 4.744 | 27.576 |
| +75 | 4.753 | 29.378 |
| +85 | 4.881 | 31.485 |
| +95 | 5.139 | 34.336 |
| +105 | 5.358 | 36.679 |
| +115 | 5.845 | 41.165 |

No-target reference: ale 2.105, epi 13.766.

## Test 2: calibration (40 states x 25 rollouts)

Empirical std of discounted return: mean 37.12 (range 0.00-108.34). Predicted aleatoric std: mean 48.051; epistemic: mean 26.678. Spearman(emp, ale) = 0.37; Spearman(emp, epi) = 0.02.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.00 | 15.9 | 26.781 | 27.916 | 27.542 |
| 3 | 0.00 | 11.1 | 25.067 | 28.737 | 28.312 |
| 4 | 0.00 | 8.6 | 23.757 | 31.250 | 30.680 |
| 5 | 0.00 | 8.1 | 23.181 | 35.240 | 34.521 |
| 6 | 0.02 | 9.2 | 22.182 | 40.036 | 39.226 |
| 8 | 0.12 | 10.3 | 24.954 | 48.717 | 47.476 |
| 10 | 0.12 | 14.8 | 25.615 | 55.316 | 53.885 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=15) mean max 90.260; no collision (n=385) mean max 73.079
- epi: collisions (n=15) mean max 82.002; no collision (n=385) mean max 61.411
