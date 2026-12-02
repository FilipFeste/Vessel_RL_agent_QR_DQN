# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] (value-scale check: {0: 47.668, 1: 39.725, 2: 37.412, 3: 44.208, 4: 39.564, 5: 38.542, 6: 34.757, 7: 45.637, 8: 38.647, 9: 39.756}); 50 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.66 | 0.34 | -33.9 | 3.4 | 83 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.02 | 0.92 | -56.8 | 55.6 | 128 | nan | nan | nan |
| train | QR-DQN ensemble | 0.12 | 0.78 | 56.6 | 14.8 | 121 | 29.374 | 41.069 | 40.487 |
| test_ale | LOS-PID | 0.84 | 0.16 | -100.5 | 3.7 | 76 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.04 | 0.92 | -130.1 | 67.4 | 121 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.06 | 0.86 | 38.1 | 15.7 | 111 | 31.735 | 39.989 | 39.416 |
| test_ale | QR-DQN seed 0 | 0.10 | 0.88 | 39.9 | 15.8 | 124 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.04 | 0.92 | 51.6 | 16.5 | 123 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.04 | 0.86 | 34.0 | 17.2 | 114 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.10 | 0.90 | -32.4 | 36.0 | 137 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.02 | 0.88 | 45.0 | 17.9 | 119 | nan | nan | nan |
| test_ale | QR-DQN seed 5 | 0.16 | 0.84 | 16.2 | 15.9 | 124 | nan | nan | nan |
| test_ale | QR-DQN seed 6 | 0.38 | 0.58 | -30.5 | 16.4 | 111 | nan | nan | nan |
| test_ale | QR-DQN seed 7 | 0.08 | 0.92 | 19.1 | 18.8 | 118 | nan | nan | nan |
| test_ale | QR-DQN seed 8 | 0.16 | 0.80 | 6.0 | 18.9 | 115 | nan | nan | nan |
| test_ale | QR-DQN seed 9 | 0.50 | 0.50 | -95.0 | 20.3 | 93 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 207.1 | 3.3 | nan | 3.728 | 43.719 | 43.629 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 209.0 | 3.0 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 207.9 | 3.3 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 209.0 | 3.1 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 200.4 | 4.1 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 217.7 | 1.9 | nan | nan | nan | nan |
| no_target | QR-DQN seed 5 | 0.00 | 1.00 | 212.3 | 2.4 | nan | nan | nan | nan |
| no_target | QR-DQN seed 6 | 0.00 | 1.00 | 185.8 | 5.9 | nan | nan | nan | nan |
| no_target | QR-DQN seed 7 | 0.00 | 1.00 | 193.4 | 5.0 | nan | nan | nan | nan |
| no_target | QR-DQN seed 8 | 0.00 | 1.00 | 200.3 | 4.2 | nan | nan | nan | nan |
| no_target | QR-DQN seed 9 | 0.00 | 1.00 | 200.7 | 4.0 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -148.1 | 3.7 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -159.0 | 76.1 | 120 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.00 | 1.00 | 31.6 | 13.7 | 94 | 29.184 | 38.408 | 38.043 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -145.7 | 3.8 | 69 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -147.3 | 73.1 | 118 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.12 | 0.88 | 36.6 | 10.6 | 91 | 30.870 | 39.586 | 39.227 |
| epi_speed4 | LOS-PID | 0.94 | 0.06 | -128.0 | 4.0 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -129.2 | 69.2 | 118 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.12 | 0.88 | 62.7 | 8.7 | 93 | 29.340 | 41.282 | 40.882 |
| epi_speed5 | LOS-PID | 0.96 | 0.04 | -127.2 | 3.5 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -130.6 | 73.6 | 118 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.12 | 0.88 | 75.5 | 8.6 | 97 | 28.253 | 43.613 | 43.122 |
| epi_speed6 | LOS-PID | 0.92 | 0.08 | -114.4 | 3.5 | 70 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -119.8 | 70.2 | 119 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.04 | 0.96 | 103.9 | 10.0 | 109 | 23.982 | 46.542 | 46.008 |
| epi_speed8 | LOS-PID | 0.92 | 0.08 | -108.8 | 3.4 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.98 | -109.5 | 70.3 | 118 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.14 | 0.86 | 82.9 | 11.1 | 113 | 25.785 | 52.566 | 51.707 |
| epi_speed10 | LOS-PID | 0.92 | 0.08 | -104.2 | 3.4 | 69 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | -101.3 | 70.7 | 115 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.14 | 0.86 | 78.8 | 13.9 | 109 | 26.239 | 57.534 | 56.389 |
| epi_speed10 | QR-DQN seed 0 | 0.04 | 0.96 | 82.9 | 15.2 | 124 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.00 | 0.34 | -7.1 | 48.8 | 162 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.30 | 0.70 | -73.7 | 38.0 | 104 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.00 | 0.38 | -3.6 | 65.2 | 443 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.58 | 0.42 | -55.9 | 14.2 | 78 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 5 | 0.14 | 0.86 | 83.4 | 10.9 | 112 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 6 | 0.00 | 1.00 | 52.6 | 31.9 | 189 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 7 | 0.00 | 1.00 | 62.0 | 20.0 | 139 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 8 | 0.00 | 1.00 | 87.3 | 16.6 | 144 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 9 | 0.46 | 0.54 | -46.2 | 23.3 | 95 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 59.042 | 40.235 |
| -105 | 53.946 | 41.436 |
| -95 | 52.049 | 42.499 |
| -85 | 49.565 | 43.386 |
| -75 | 46.584 | 41.325 |
| -65 | 42.983 | 39.782 |
| -55 | 42.805 | 38.466 |
| -45 | 42.270 | 40.363 |
| -35 | 40.280 | 40.320 |
| -25 | 41.177 | 38.206 |
| -15 | 41.336 | 37.039 |
| -5 | 38.758 | 40.079 |
| +5 | 35.557 | 44.723 |
| +15 | 22.869 | 41.794 |
| +25 | 12.261 | 34.931 |
| +35 | 8.594 | 34.624 |
| +45 | 6.021 | 35.947 |
| +55 | 5.499 | 36.600 |
| +65 | 5.227 | 37.386 |
| +75 | 5.176 | 38.117 |
| +85 | 5.200 | 38.949 |
| +95 | 5.272 | 39.970 |
| +105 | 5.419 | 41.266 |
| +115 | 5.702 | 43.038 |

No-target reference: ale 3.728, epi 43.719.

## Test 2: calibration (40 states x 25 rollouts)

Empirical std of discounted return: mean 41.22 (range 0.00-125.53). Predicted aleatoric std: mean 50.207; epistemic: mean 39.584. Spearman(emp, ale) = 0.39; Spearman(emp, epi) = -0.04.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.00 | 13.7 | 29.184 | 38.408 | 38.043 |
| 3 | 0.12 | 10.6 | 30.870 | 39.586 | 39.227 |
| 4 | 0.12 | 8.7 | 29.340 | 41.282 | 40.882 |
| 5 | 0.12 | 8.6 | 28.253 | 43.613 | 43.122 |
| 6 | 0.04 | 10.0 | 23.982 | 46.542 | 46.008 |
| 8 | 0.14 | 11.1 | 25.785 | 52.566 | 51.707 |
| 10 | 0.14 | 13.9 | 26.239 | 57.534 | 56.389 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=37) mean max 84.858; no collision (n=363) mean max 73.873
- epi: collisions (n=37) mean max 65.688; no collision (n=363) mean max 62.639
