# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 2.812, 1: 3.653, 2: 2.445, 3: 2.954, 4: 2.139}); 20 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.60 | 0.40 | -218.2 | 5.2 | 74 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.00 | 0.80 | -2.4 | 31.3 | 126 | nan | nan | nan |
| train | QR-DQN ensemble | 0.65 | 0.35 | -210.7 | 2.5 | 72 | 0.593 | 18.586 | 18.582 |
| test_ale | LOS-PID | 0.80 | 0.20 | -340.9 | 5.5 | 82 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.00 | 0.75 | -25.0 | 34.7 | 113 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.70 | 0.30 | -252.4 | 2.6 | 78 | 0.675 | 18.014 | 18.009 |
| test_ale | QR-DQN seed 0 | 0.70 | 0.30 | -252.1 | 2.6 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.75 | 0.20 | -297.8 | 4.5 | 79 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.80 | 0.20 | -348.1 | 6.0 | 78 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.75 | 0.25 | -282.4 | 2.6 | 78 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.75 | 0.25 | -287.5 | 3.0 | 78 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 133.3 | 5.1 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 133.3 | 5.1 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 193.4 | 1.9 | nan | 0.363 | 21.352 | 21.351 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 201.2 | 1.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 208.9 | 1.2 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 118.8 | 5.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 192.0 | 2.0 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 191.5 | 2.0 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -463.5 | 6.0 | 70 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.05 | 0.60 | -96.3 | 46.8 | 101 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 1.00 | 0.00 | -442.7 | 3.0 | 69 | 0.746 | 16.360 | 16.349 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -453.2 | 5.4 | 70 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 0.85 | -40.4 | 34.4 | 108 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 1.00 | 0.00 | -433.5 | 2.6 | 69 | 0.671 | 16.945 | 16.939 |
| epi_speed4 | LOS-PID | 0.95 | 0.05 | -417.9 | 4.8 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.05 | 0.55 | -52.9 | 38.8 | 122 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 1.00 | 0.00 | -422.1 | 2.3 | 69 | 0.655 | 17.359 | 17.351 |
| epi_speed5 | LOS-PID | 0.85 | 0.15 | -356.0 | 4.8 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.05 | 0.55 | -42.1 | 37.0 | 128 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 1.00 | 0.00 | -417.4 | 2.2 | 69 | 0.580 | 17.857 | 17.855 |
| epi_speed6 | LOS-PID | 0.65 | 0.35 | -255.3 | 5.4 | 75 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 0.75 | -5.7 | 33.7 | 144 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.80 | 0.20 | -319.4 | 3.2 | 71 | 0.634 | 17.923 | 17.921 |
| epi_speed8 | LOS-PID | 0.95 | 0.05 | -418.0 | 5.2 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.60 | -3.9 | 32.6 | 159 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 1.00 | 0.00 | -426.6 | 2.9 | 68 | 0.584 | 17.974 | 17.973 |
| epi_speed10 | LOS-PID | 0.80 | 0.20 | -332.7 | 5.4 | 73 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | 31.1 | 21.2 | 146 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.85 | 0.15 | -342.5 | 3.4 | 71 | 0.660 | 19.331 | 19.328 |
| epi_speed10 | QR-DQN seed 0 | 0.85 | 0.15 | -357.0 | 5.5 | 71 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.85 | 0.10 | -369.9 | 5.8 | 71 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.85 | 0.15 | -380.1 | 7.2 | 71 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.90 | 0.10 | -375.5 | 3.7 | 70 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.90 | 0.10 | -372.4 | 3.3 | 71 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 0.529 | 19.100 |
| -105 | 0.521 | 19.333 |
| -95 | 0.489 | 18.739 |
| -85 | 0.517 | 18.558 |
| -75 | 0.516 | 18.060 |
| -65 | 0.564 | 17.689 |
| -55 | 0.602 | 17.063 |
| -45 | 0.660 | 16.657 |
| -35 | 0.734 | 16.283 |
| -25 | 0.786 | 16.198 |
| -15 | 0.808 | 16.478 |
| -5 | 0.817 | 17.019 |
| +5 | 0.770 | 18.650 |
| +15 | 0.730 | 19.976 |
| +25 | 0.706 | 20.689 |
| +35 | 0.678 | 21.294 |
| +45 | 0.657 | 21.816 |
| +55 | 0.642 | 22.280 |
| +65 | 0.639 | 22.641 |
| +75 | 0.649 | 22.943 |
| +85 | 0.666 | 23.363 |
| +95 | 0.687 | 23.622 |
| +105 | 0.697 | 23.956 |
| +115 | 0.685 | 24.479 |

No-target reference: ale 0.363, epi 21.352.

## Test 2: calibration (24 states x 25 rollouts)

Empirical std of discounted return: mean 52.11 (range 0.00-142.52). Predicted aleatoric std: mean 0.668; epistemic: mean 16.708. Spearman(emp, ale) = -0.40; Spearman(emp, epi) = 0.16.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 1.00 | 3.0 | 0.746 | 16.360 | 16.349 |
| 3 | 1.00 | 2.6 | 0.671 | 16.945 | 16.939 |
| 4 | 1.00 | 2.3 | 0.655 | 17.359 | 17.351 |
| 5 | 1.00 | 2.2 | 0.580 | 17.857 | 17.855 |
| 6 | 0.80 | 3.2 | 0.634 | 17.923 | 17.921 |
| 8 | 1.00 | 2.9 | 0.584 | 17.974 | 17.973 |
| 10 | 0.85 | 3.4 | 0.660 | 19.331 | 19.328 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=147) mean max 0.900; no collision (n=13) mean max 0.929
- epi: collisions (n=147) mean max 19.756; no collision (n=13) mean max 24.718
