# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2] (value-scale check: {0: 1.526, 1: 1.16, 2: 1.385}); 2 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.00 | 1.00 | 118.2 | 5.9 | 75 | nan | nan | nan |
| train | QR-DQN ensemble | 0.50 | 0.50 | 77.9 | 5.4 | 70 | 0.376 | 0.625 | 0.621 |
| test_ale | LOS-PID | 1.00 | 0.00 | 40.4 | 4.9 | 68 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 1.00 | 0.00 | 46.8 | 4.0 | 70 | 0.390 | 0.589 | 0.585 |
| test_ale | QR-DQN seed 0 | 1.00 | 0.00 | 41.5 | 4.6 | 71 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 1.00 | 0.00 | 44.8 | 4.4 | 71 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 1.00 | 0.00 | 52.8 | 3.5 | 70 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 129.9 | 5.2 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 162.3 | 3.3 | nan | 0.378 | 0.645 | 0.641 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 152.5 | 3.8 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 167.3 | 3.3 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 157.5 | 3.8 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | 31.3 | 6.7 | 70 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 1.00 | 0.00 | 55.0 | 3.6 | 70 | 0.370 | 0.596 | 0.593 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | 55.2 | 4.5 | 69 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 1.00 | 0.00 | 50.9 | 4.6 | 69 | 0.383 | 0.694 | 0.690 |
| epi_speed4 | LOS-PID | 1.00 | 0.00 | 59.6 | 4.4 | 69 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 1.00 | 0.00 | 67.1 | 3.6 | 70 | 0.382 | 0.632 | 0.627 |
| epi_speed5 | LOS-PID | 1.00 | 0.00 | 46.8 | 5.1 | 69 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 1.00 | 0.00 | 54.9 | 4.3 | 67 | 0.384 | 0.503 | 0.496 |
| epi_speed6 | LOS-PID | 0.50 | 0.50 | 85.6 | 4.7 | 82 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 1.00 | 0.00 | 56.8 | 3.1 | 70 | 0.378 | 0.858 | 0.853 |
| epi_speed8 | LOS-PID | 0.50 | 0.50 | 53.6 | 6.0 | 76 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 1.00 | 0.00 | 24.3 | 4.1 | 71 | 0.396 | 0.975 | 0.970 |
| epi_speed10 | LOS-PID | 0.50 | 0.50 | 111.1 | 3.7 | 80 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.50 | 0.50 | 81.9 | 5.7 | 71 | 0.376 | 1.302 | 1.299 |
| epi_speed10 | QR-DQN seed 0 | 0.50 | 0.50 | 85.7 | 5.4 | 70 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.50 | 0.50 | 85.3 | 5.9 | 72 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.50 | 0.50 | 62.2 | 8.2 | 73 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 0.379 | 0.325 |
| -105 | 0.378 | 0.251 |
| -95 | 0.393 | 0.197 |
| -85 | 0.361 | 0.569 |
| -75 | 0.371 | 0.598 |
| -65 | 0.394 | 0.715 |
| -55 | 0.398 | 0.926 |
| -45 | 0.390 | 0.821 |
| -35 | 0.394 | 0.679 |
| -25 | 0.400 | 0.567 |
| -15 | 0.407 | 0.491 |
| -5 | 0.415 | 0.406 |
| +5 | 0.414 | 0.357 |

No-target reference: ale 0.378, epi 0.645.

## Test 2: calibration (2 states x 2 rollouts)

Empirical std of discounted return: mean 0.17 (range 0.00-0.34). Predicted aleatoric std: mean 0.375; epistemic: mean 0.703. Spearman(emp, ale) = 1.00; Spearman(emp, epi) = 1.00.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 1.00 | 3.6 | 0.370 | 0.596 | 0.593 |
| 3 | 1.00 | 4.6 | 0.383 | 0.694 | 0.690 |
| 4 | 1.00 | 3.6 | 0.382 | 0.632 | 0.627 |
| 5 | 1.00 | 4.3 | 0.384 | 0.503 | 0.496 |
| 6 | 1.00 | 3.1 | 0.378 | 0.858 | 0.853 |
| 8 | 1.00 | 4.1 | 0.396 | 0.975 | 0.970 |
| 10 | 0.50 | 5.7 | 0.376 | 1.302 | 1.299 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=15) mean max 0.500; no collision (n=1) mean max 0.557
- epi: collisions (n=15) mean max 1.203; no collision (n=1) mean max 3.073
