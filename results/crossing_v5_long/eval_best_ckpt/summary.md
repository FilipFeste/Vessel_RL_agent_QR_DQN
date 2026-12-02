# Crossing experiment: evaluation summary (auto-generated)

Members used: seeds [0, 1, 2, 3, 4] (value-scale check: {0: 40.769, 1: 43.242, 2: 37.567, 3: 75.062, 4: 56.382}); 50 episodes per set.

## Test 4: performance

| set | policy | collision | success | return | mean abs e [m] | mean min dist [m] | ale | epi | epi_q |
|---|---|---|---|---|---|---|---|---|---|
| train | LOS-PID | 0.66 | 0.34 | -33.9 | 3.4 | 83 | nan | nan | nan |
| train | LOS-PID + CPA rule | 0.02 | 0.92 | -56.8 | 55.6 | 128 | nan | nan | nan |
| train | QR-DQN ensemble | 0.04 | 0.94 | 83.5 | 14.3 | 132 | 29.634 | 47.462 | 42.652 |
| test_ale | LOS-PID | 0.84 | 0.16 | -100.5 | 3.7 | 76 | nan | nan | nan |
| test_ale | LOS-PID + CPA rule | 0.04 | 0.92 | -130.1 | 67.4 | 121 | nan | nan | nan |
| test_ale | QR-DQN ensemble | 0.02 | 0.92 | 52.8 | 16.8 | 125 | 35.260 | 49.057 | 43.532 |
| test_ale | QR-DQN seed 0 | 0.04 | 0.96 | 50.2 | 16.7 | 141 | nan | nan | nan |
| test_ale | QR-DQN seed 1 | 0.02 | 0.96 | 50.3 | 22.4 | 149 | nan | nan | nan |
| test_ale | QR-DQN seed 2 | 0.06 | 0.88 | 32.1 | 18.8 | 126 | nan | nan | nan |
| test_ale | QR-DQN seed 3 | 0.04 | 0.94 | 31.8 | 17.1 | 116 | nan | nan | nan |
| test_ale | QR-DQN seed 4 | 0.02 | 0.88 | 49.3 | 18.4 | 117 | nan | nan | nan |
| no_target | LOS-PID | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | LOS-PID + CPA rule | 0.00 | 1.00 | 208.6 | 2.9 | nan | nan | nan | nan |
| no_target | QR-DQN ensemble | 0.00 | 1.00 | 216.1 | 2.3 | nan | 1.422 | 35.575 | 35.571 |
| no_target | QR-DQN seed 0 | 0.00 | 1.00 | 220.3 | 1.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 1 | 0.00 | 1.00 | 214.8 | 2.4 | nan | nan | nan | nan |
| no_target | QR-DQN seed 2 | 0.00 | 1.00 | 214.0 | 2.5 | nan | nan | nan | nan |
| no_target | QR-DQN seed 3 | 0.00 | 1.00 | 213.4 | 2.6 | nan | nan | nan | nan |
| no_target | QR-DQN seed 4 | 0.00 | 1.00 | 222.0 | 1.3 | nan | nan | nan | nan |
| epi_speed2 | LOS-PID | 1.00 | 0.00 | -148.1 | 3.7 | 69 | nan | nan | nan |
| epi_speed2 | LOS-PID + CPA rule | 0.00 | 1.00 | -159.0 | 76.1 | 120 | nan | nan | nan |
| epi_speed2 | QR-DQN ensemble | 0.00 | 1.00 | 17.7 | 21.7 | 114 | 33.731 | 46.201 | 41.133 |
| epi_speed3 | LOS-PID | 1.00 | 0.00 | -145.7 | 3.8 | 69 | nan | nan | nan |
| epi_speed3 | LOS-PID + CPA rule | 0.00 | 1.00 | -147.3 | 73.1 | 118 | nan | nan | nan |
| epi_speed3 | QR-DQN ensemble | 0.00 | 1.00 | 72.1 | 11.3 | 110 | 33.415 | 51.540 | 45.525 |
| epi_speed4 | LOS-PID | 0.94 | 0.06 | -128.0 | 4.0 | 69 | nan | nan | nan |
| epi_speed4 | LOS-PID + CPA rule | 0.00 | 1.00 | -129.2 | 69.2 | 118 | nan | nan | nan |
| epi_speed4 | QR-DQN ensemble | 0.00 | 1.00 | 100.7 | 9.3 | 115 | 33.785 | 57.505 | 50.376 |
| epi_speed5 | LOS-PID | 0.96 | 0.04 | -127.2 | 3.5 | 70 | nan | nan | nan |
| epi_speed5 | LOS-PID + CPA rule | 0.00 | 1.00 | -130.6 | 73.6 | 118 | nan | nan | nan |
| epi_speed5 | QR-DQN ensemble | 0.00 | 1.00 | 114.1 | 9.3 | 119 | 35.378 | 63.713 | 55.365 |
| epi_speed6 | LOS-PID | 0.92 | 0.08 | -114.4 | 3.5 | 70 | nan | nan | nan |
| epi_speed6 | LOS-PID + CPA rule | 0.00 | 1.00 | -119.8 | 70.2 | 119 | nan | nan | nan |
| epi_speed6 | QR-DQN ensemble | 0.00 | 1.00 | 128.2 | 9.5 | 132 | 37.462 | 69.839 | 59.880 |
| epi_speed8 | LOS-PID | 0.92 | 0.08 | -108.8 | 3.4 | 69 | nan | nan | nan |
| epi_speed8 | LOS-PID + CPA rule | 0.00 | 0.98 | -109.5 | 70.3 | 118 | nan | nan | nan |
| epi_speed8 | QR-DQN ensemble | 0.00 | 1.00 | 125.9 | 11.1 | 133 | 43.662 | 81.641 | 68.547 |
| epi_speed10 | LOS-PID | 0.92 | 0.08 | -104.2 | 3.4 | 69 | nan | nan | nan |
| epi_speed10 | LOS-PID + CPA rule | 0.00 | 0.90 | -101.3 | 70.7 | 115 | nan | nan | nan |
| epi_speed10 | QR-DQN ensemble | 0.12 | 0.88 | 59.2 | 18.6 | 112 | 48.871 | 84.635 | 71.607 |
| epi_speed10 | QR-DQN seed 0 | 0.44 | 0.44 | -176.8 | 63.1 | 93 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 1 | 0.00 | 1.00 | 20.4 | 30.0 | 205 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 2 | 0.30 | 0.70 | -16.2 | 23.1 | 98 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 3 | 0.10 | 0.52 | -4.6 | 60.3 | 222 | nan | nan | nan |
| epi_speed10 | QR-DQN seed 4 | 0.46 | 0.54 | -14.5 | 12.8 | 84 | nan | nan | nan |

## Test 1: uncertainty along the encounter (ensemble, test_ale)

| t - t_CPA [s] | ale | epi |
|---|---|---|
| -115 | 50.233 | 30.215 |
| -105 | 47.881 | 30.503 |
| -95 | 44.704 | 30.907 |
| -85 | 42.612 | 31.656 |
| -75 | 40.501 | 32.486 |
| -65 | 38.728 | 35.069 |
| -55 | 38.763 | 38.330 |
| -45 | 38.036 | 41.304 |
| -35 | 35.732 | 41.875 |
| -25 | 34.927 | 43.820 |
| -15 | 32.194 | 44.922 |
| -5 | 29.555 | 46.746 |
| +5 | 28.238 | 49.274 |
| +15 | 25.806 | 51.155 |
| +25 | 19.676 | 51.782 |
| +35 | 18.830 | 52.171 |
| +45 | 19.516 | 54.070 |
| +55 | 20.903 | 56.797 |
| +65 | 22.331 | 59.200 |
| +75 | 23.632 | 61.130 |
| +85 | 25.880 | 64.911 |
| +95 | 27.474 | 67.287 |
| +105 | 29.667 | 70.914 |
| +115 | 32.146 | 75.116 |

No-target reference: ale 1.422, epi 35.575.

## Test 2: calibration (40 states x 25 rollouts)

Empirical std of discounted return: mean 33.45 (range 0.00-99.85). Predicted aleatoric std: mean 44.782; epistemic: mean 36.096. Spearman(emp, ale) = 0.27; Spearman(emp, epi) = -0.27.

## Test 3: epistemic vs target speed (intention fixed)

| speed | collision | mean abs e | ale | epi | epi_q |
|---|---|---|---|---|---|
| 2 | 0.00 | 21.7 | 33.731 | 46.201 | 41.133 |
| 3 | 0.00 | 11.3 | 33.415 | 51.540 | 45.525 |
| 4 | 0.00 | 9.3 | 33.785 | 57.505 | 50.376 |
| 5 | 0.00 | 9.3 | 35.378 | 63.713 | 55.365 |
| 6 | 0.00 | 9.5 | 37.462 | 69.839 | 59.880 |
| 8 | 0.00 | 11.1 | 43.662 | 81.641 | 68.547 |
| 10 | 0.12 | 18.6 | 48.871 | 84.635 | 71.607 |

## Uncertainty in collision vs non-collision episodes (max over episode)

- ale: collisions (n=7) mean max 103.429; no collision (n=393) mean max 63.330
- epi: collisions (n=7) mean max 125.587; no collision (n=393) mean max 95.229
