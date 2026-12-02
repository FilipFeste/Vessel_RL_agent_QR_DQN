# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 2.983, 1: 2.424, 2: 6.959, 3: 2.376, 4: 2.113}); 20 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.60 | 0.40 | 51.8 | 5.2 | 74 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.00 | 0.80 | -2.4 | 31.3 | 126 | nan | nan | nan |
| train | QR-DQN ensemble | 0.65 | 0.35 | 90.6 | 1.8 | 72 | 0.530 | 10.311 | 10.307 |
| test_ale | LOS-PID | 0.80 | 0.20 | 19.1 | 5.5 | 82 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.00 | 0.75 | -25.0 | 34.7 | 113 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.75 | 0.25 | 62.0 | 2.0 | 79 | 0.616 | 9.880 | 9.874 |
| test_ale | QR-DQN seed 0 | 0.70 | 0.30 | 62.9 | 2.6 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.75 | 0.25 | 59.6 | 2.1 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.80 | 0.20 | 46.7 | 2.5 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.75 | 0.25 | 56.9 | 2.4 | 80 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.75 | 0.25 | 50.0 | 3.0 | 78 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 133.3 | 5.1 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 133.3 | 5.1 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 204.8 | 1.4 | nan | 0.264 | 12.636 | 12.636 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 201.2 | 1.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 204.4 | 1.4 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 204.4 | 1.5 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 192.8 | 1.9 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 191.5 | 2.0 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -13.5 | 6.0 | 70 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.05 | 0.60 | -73.8 | 46.8 | 101 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 1.00 | 0.00 | 13.4 | 2.2 | 69 | 0.686 | 8.968 | 8.958 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -3.2 | 5.4 | 70 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 0.85 | -40.4 | 34.4 | 108 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 1.00 | 0.00 | 22.2 | 1.9 | 70 | 0.622 | 9.050 | 9.043 |
| epi_speed4 | LOS-PID | 0.95 | 0.05 | 9.6 | 4.8 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.05 | 0.55 | -30.4 | 38.8 | 122 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 1.00 | 0.00 | 35.4 | 1.6 | 70 | 0.612 | 9.305 | 9.298 |
| epi_speed5 | LOS-PID | 0.85 | 0.15 | 26.5 | 4.8 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.05 | 0.55 | -19.6 | 37.0 | 128 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 1.00 | 0.00 | 39.0 | 1.6 | 69 | 0.560 | 9.200 | 9.196 |
| epi_speed6 | LOS-PID | 0.65 | 0.35 | 37.2 | 5.4 | 75 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 0.75 | -5.7 | 33.7 | 144 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.75 | 0.25 | 53.3 | 2.5 | 72 | 0.613 | 9.655 | 9.651 |
| epi_speed8 | LOS-PID | 0.95 | 0.05 | 9.5 | 5.2 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.60 | -3.9 | 32.6 | 159 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 1.00 | 0.00 | 30.7 | 2.1 | 67 | 0.569 | 8.728 | 8.725 |
| epi_speed10 | LOS-PID | 0.80 | 0.20 | 27.3 | 5.4 | 73 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | 31.1 | 21.2 | 146 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.85 | 0.15 | 46.4 | 2.7 | 71 | 0.642 | 9.788 | 9.784 |
| epi_speed10 | QR-DQN seed 0 | 0.85 | 0.15 | 25.5 | 5.5 | 71 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.85 | 0.15 | 38.5 | 3.3 | 73 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.80 | 0.10 | -17.4 | 15.6 | 120 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.85 | 0.15 | 37.9 | 3.4 | 72 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.90 | 0.10 | 32.6 | 3.3 | 71 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 0.460 | 10.463 |
| -105 | 0.465 | 10.587 |
| -95 | 0.428 | 9.994 |
| -85 | 0.460 | 9.862 |
| -75 | 0.439 | 9.650 |
| -65 | 0.492 | 9.465 |
| -55 | 0.520 | 9.141 |
| -45 | 0.578 | 8.957 |
| -35 | 0.673 | 8.637 |
| -25 | 0.772 | 8.450 |
| -15 | 0.826 | 8.657 |
| -5 | 0.811 | 9.450 |
| +5 | 0.663 | 11.610 |
| +15 | 0.556 | 12.972 |
| +25 | 0.519 | 13.489 |
| +35 | 0.495 | 13.884 |
| +45 | 0.485 | 14.339 |
| +55 | 0.479 | 14.604 |
| +65 | 0.481 | 14.907 |
| +75 | 0.511 | 15.352 |
| +85 | 0.539 | 15.783 |
| +95 | 0.570 | 15.825 |
| +105 | 0.597 | 15.854 |
| +115 | 0.609 | 15.808 |

No-target reference: ale 0.264, epi 12.636.

## Test 2: calibration (24 states x 25 rollouts)

Empirical std of discounted return: mean 10.01 (range 0.00-26.41). Predicted aleatoric std: mean 0.639; epistemic: mean 8.838. Spearman(emp, ale) = -0.52; Spearman(emp, epi) = 0.18.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 1.00 | 2.2 | 0.686 | 8.968 | 8.958 |
| 3 | 1.00 | 1.9 | 0.622 | 9.050 | 9.043 |
| 4 | 1.00 | 1.6 | 0.612 | 9.305 | 9.298 |
| 5 | 1.00 | 1.6 | 0.560 | 9.200 | 9.196 |
| 6 | 0.75 | 2.5 | 0.613 | 9.655 | 9.651 |
| 8 | 1.00 | 2.1 | 0.569 | 8.728 | 8.725 |
| 10 | 0.85 | 2.7 | 0.642 | 9.788 | 9.784 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=147) mean max 0.901; no collision (n=13) mean max 0.911
- epi: collisions (n=147) mean max 11.038; no collision (n=13) mean max 15.465
