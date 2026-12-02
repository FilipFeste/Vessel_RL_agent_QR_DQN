# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 34.215, 1: 29.135, 2: 25.98, 3: 37.215, 4: 29.33}); 20 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.70 | 0.30 | -44.2 | 3.6 | 83 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.00 | 0.90 | -47.3 | 60.2 | 122 | nan | nan | nan |
| train | QR-DQN ensemble | 0.10 | 0.85 | 58.3 | 15.4 | 116 | 26.571 | 26.192 | 25.592 |
| test_ale | LOS-PID | 0.85 | 0.15 | -105.8 | 4.0 | 75 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.10 | 0.90 | -134.5 | 65.8 | 116 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.05 | 0.90 | 35.7 | 18.0 | 112 | 28.561 | 29.318 | 28.698 |
| test_ale | QR-DQN seed 0 | 0.10 | 0.85 | 40.9 | 15.6 | 122 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.10 | 0.90 | 33.6 | 16.4 | 116 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.10 | 0.85 | 24.1 | 15.1 | 106 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.10 | 0.90 | -37.2 | 38.7 | 136 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.05 | 0.90 | 34.4 | 17.7 | 112 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 209.3 | 2.8 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 209.3 | 2.8 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 211.3 | 2.8 | nan | 2.123 | 13.757 | 13.736 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 210.5 | 2.7 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 206.4 | 3.4 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 208.8 | 3.1 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 202.8 | 3.8 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 217.9 | 1.8 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -149.1 | 3.9 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -160.1 | 75.8 | 120 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.00 | 1.00 | 27.6 | 16.1 | 106 | 26.075 | 27.394 | 27.032 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -147.0 | 4.1 | 69 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -145.4 | 72.8 | 119 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.00 | 1.00 | 66.7 | 11.0 | 101 | 25.002 | 28.666 | 28.240 |
| epi_speed4 | LOS-PID | 0.95 | 0.05 | -129.5 | 3.8 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -133.2 | 69.3 | 117 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.00 | 1.00 | 96.2 | 8.7 | 102 | 23.844 | 31.342 | 30.771 |
| epi_speed5 | LOS-PID | 1.00 | 0.00 | -136.8 | 3.4 | 69 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -140.0 | 77.8 | 114 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.00 | 1.00 | 107.4 | 8.6 | 100 | 23.673 | 35.158 | 34.423 |
| epi_speed6 | LOS-PID | 0.90 | 0.10 | -109.5 | 3.6 | 69 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -110.9 | 65.2 | 118 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.00 | 1.00 | 123.6 | 8.8 | 115 | 21.401 | 39.823 | 39.047 |
| epi_speed8 | LOS-PID | 0.95 | 0.05 | -118.7 | 3.4 | 70 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.95 | -99.6 | 63.0 | 117 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.10 | 0.90 | 101.2 | 10.2 | 122 | 24.339 | 49.361 | 48.157 |
| epi_speed10 | LOS-PID | 0.85 | 0.15 | -82.8 | 3.1 | 71 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.95 | -98.6 | 68.3 | 115 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.15 | 0.85 | 67.9 | 15.0 | 117 | 25.984 | 55.232 | 53.762 |
| epi_speed10 | QR-DQN seed 0 | 0.05 | 0.95 | 79.5 | 15.4 | 128 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.00 | 0.45 | -3.8 | 47.8 | 166 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.35 | 0.65 | -86.4 | 38.0 | 101 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.00 | 0.30 | -4.2 | 68.8 | 470 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.60 | 0.40 | -59.5 | 13.8 | 79 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 53.473 | 28.074 |
| -105 | 50.978 | 31.465 |
| -95 | 47.400 | 32.609 |
| -85 | 46.435 | 31.166 |
| -75 | 43.769 | 24.919 |
| -65 | 40.437 | 23.056 |
| -55 | 38.658 | 22.114 |
| -45 | 34.341 | 21.251 |
| -35 | 33.196 | 21.375 |
| -25 | 38.923 | 21.824 |
| -15 | 37.701 | 21.892 |
| -5 | 34.895 | 23.524 |
| +5 | 31.289 | 30.184 |
| +15 | 20.795 | 27.623 |
| +25 | 12.841 | 24.062 |
| +35 | 9.158 | 23.747 |
| +45 | 5.708 | 24.064 |
| +55 | 4.993 | 25.100 |
| +65 | 4.812 | 26.781 |
| +75 | 4.829 | 28.592 |
| +85 | 4.919 | 30.941 |
| +95 | 5.113 | 33.510 |
| +105 | 5.506 | 37.206 |
| +115 | 5.886 | 40.602 |

No-target reference: ale 2.123, epi 13.757.

## Test 2: calibration (25 states x 25 rollouts)

Empirical std of discounted return: mean 36.38 (range 0.00-105.67). Predicted aleatoric std: mean 50.443; epistemic: mean 28.550. Spearman(emp, ale) = 0.36; Spearman(emp, epi) = 0.03.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.00 | 16.1 | 26.075 | 27.394 | 27.032 |
| 3 | 0.00 | 11.0 | 25.002 | 28.666 | 28.240 |
| 4 | 0.00 | 8.7 | 23.844 | 31.342 | 30.771 |
| 5 | 0.00 | 8.6 | 23.673 | 35.158 | 34.423 |
| 6 | 0.00 | 8.8 | 21.401 | 39.823 | 39.047 |
| 8 | 0.10 | 10.2 | 24.339 | 49.361 | 48.157 |
| 10 | 0.15 | 15.0 | 25.984 | 55.232 | 53.762 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=6) mean max 97.157; no collision (n=154) mean max 72.772
- epi: collisions (n=6) mean max 89.504; no collision (n=154) mean max 61.318
