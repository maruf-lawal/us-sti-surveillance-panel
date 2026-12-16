# Results: baseline forecasts (benchmark version 1.1.0)

Produced by `benchmark/code/b3_report.py` from the files in this folder. All forecasts are for reported annual cases in the 50 states and DC; scores pool the 1-, 2- and 3-year horizons unless stated. Maryland's 2021 counts, which CDC flags as suppressed, are not used (see `docs/TASK.md`).

Columns: **rel. WIS** = relative weighted interval score against persistence: for each indicator and state, the method's mean WIS divided by persistence's on the same forecasts, then the geometric mean over states (and, when indicators are pooled, over indicators, so each counts equally). Below 1 is better than persistence. **Pooled rel. WIS** = the version 1.0.0 summary, which first averages WIS over indicators within each state and is therefore dominated by chlamydia. **MdAPE** = median absolute percentage error of the point forecast; **MdPE** = median percentage error (negative = forecasts below what was reported); **cov. 50 / 95** = share of reported values inside the 50% and 95% prediction intervals (nominal: 50 and 95). Percentage errors leave out targets with 0 reported cases.

## Four indicators, by period

| Method | Target years | Forecasts | Rel. WIS | Pooled rel. WIS | MdAPE % | MdPE % | Cov. 50 % | Cov. 95 % |
|---|---|---|---|---|---|---|---|---|
| combination | 2010-2019 | 6120 | 1.362 | 1.173 | 19.6 | -10.4 | 56.6 | 96.8 |
| combination | 2020-2021 | 1212 | 1.107 | 1.006 | 23.1 | -9.9 | 44.1 | 91.2 |
| combination | 2022-2023 | 1212 | 1.101 | 1.069 | 17.5 | -6.4 | 50.1 | 96.0 |
| damped | 2010-2019 | 6120 | 1.192 | 1.219 | 18.8 | -8.4 | 55.9 | 96.4 |
| damped | 2020-2021 | 1212 | 1.065 | 0.942 | 21.8 | -6.8 | 41.7 | 92.2 |
| damped | 2022-2023 | 1212 | 1.150 | 1.021 | 18.6 | -2.0 | 46.7 | 95.8 |
| linear5 | 2010-2019 | 6120 | 2.042 | 1.554 | 19.3 | -5.7 | 54.9 | 96.8 |
| linear5 | 2020-2021 | 1212 | 1.268 | 1.064 | 22.7 | -2.9 | 45.4 | 91.3 |
| linear5 | 2022-2023 | 1212 | 1.191 | 1.133 | 18.7 | -3.3 | 50.4 | 95.9 |
| loglinear5 | 2010-2019 | 6120 | 1.562 | 1.480 | 22.8 | -1.4 | 54.0 | 95.9 |
| loglinear5 | 2020-2021 | 1212 | 1.352 | 1.063 | 26.3 | 6.9 | 44.3 | 92.0 |
| loglinear5 | 2022-2023 | 1212 | 1.390 | 1.172 | 23.7 | 4.4 | 48.7 | 95.8 |
| mean5 | 2010-2019 | 6120 | 1.068 | 1.200 | 31.3 | -26.7 | 51.3 | 93.3 |
| mean5 | 2020-2021 | 1212 | 1.030 | 1.007 | 39.5 | -38.4 | 34.2 | 85.1 |
| mean5 | 2022-2023 | 1212 | 1.194 | 1.592 | 35.8 | -34.4 | 36.1 | 89.8 |
| persistence | 2010-2019 | 6120 | 1.000 | 1.000 | 20.0 | -13.9 | 53.5 | 95.4 |
| persistence | 2020-2021 | 1212 | 1.000 | 1.000 | 24.5 | -18.1 | 39.2 | 86.8 |
| persistence | 2022-2023 | 1212 | 1.000 | 1.000 | 19.1 | -11.1 | 45.0 | 93.6 |

## Chlamydia

| Method | Target years | Forecasts | Rel. WIS | MdAPE % | MdPE % | Cov. 50 % | Cov. 95 % |
|---|---|---|---|---|---|---|---|
| combination | 2010-2019 | 1530 | 1.082 | 7.0 | -5.4 | 58.7 | 96.7 |
| combination | 2020-2021 | 303 | 0.980 | 10.9 | 10.5 | 15.5 | 74.3 |
| combination | 2022-2023 | 303 | 1.050 | 7.2 | 3.2 | 44.9 | 94.4 |
| damped | 2010-2019 | 1530 | 1.218 | 6.4 | -2.4 | 55.6 | 97.1 |
| damped | 2020-2021 | 303 | 0.911 | 13.4 | 12.8 | 16.8 | 81.2 |
| damped | 2022-2023 | 303 | 0.968 | 7.4 | 5.1 | 45.5 | 96.0 |
| linear5 | 2010-2019 | 1530 | 1.252 | 6.3 | -0.8 | 51.2 | 95.5 |
| linear5 | 2020-2021 | 303 | 1.007 | 16.6 | 16.3 | 16.8 | 75.2 |
| linear5 | 2022-2023 | 303 | 1.109 | 8.8 | 3.5 | 41.9 | 90.4 |
| loglinear5 | 2010-2019 | 1530 | 1.418 | 7.0 | 0.4 | 51.3 | 97.1 |
| loglinear5 | 2020-2021 | 303 | 0.995 | 18.5 | 18.4 | 21.5 | 81.2 |
| loglinear5 | 2022-2023 | 303 | 1.084 | 8.5 | 3.7 | 45.9 | 94.7 |
| mean5 | 2010-2019 | 1530 | 1.217 | 15.0 | -14.9 | 50.7 | 91.2 |
| mean5 | 2020-2021 | 303 | 0.994 | 6.2 | 1.3 | 14.9 | 63.7 |
| mean5 | 2022-2023 | 303 | 1.699 | 7.0 | 5.0 | 14.2 | 77.9 |
| persistence | 2010-2019 | 1530 | 1.000 | 8.0 | -7.2 | 53.2 | 94.2 |
| persistence | 2020-2021 | 303 | 1.000 | 9.2 | 7.3 | 13.5 | 62.7 |
| persistence | 2022-2023 | 303 | 1.000 | 6.0 | 2.2 | 36.6 | 86.5 |

## P&S syphilis

| Method | Target years | Forecasts | Rel. WIS | MdAPE % | MdPE % | Cov. 50 % | Cov. 95 % |
|---|---|---|---|---|---|---|---|
| combination | 2010-2019 | 1530 | 1.492 | 26.6 | -15.3 | 60.2 | 98.2 |
| combination | 2020-2021 | 303 | 1.205 | 26.6 | -20.3 | 59.1 | 97.7 |
| combination | 2022-2023 | 303 | 1.147 | 23.0 | -11.6 | 48.8 | 96.7 |
| damped | 2010-2019 | 1530 | 1.206 | 26.5 | -12.0 | 60.9 | 96.9 |
| damped | 2020-2021 | 303 | 1.150 | 24.7 | -14.1 | 57.1 | 95.7 |
| damped | 2022-2023 | 303 | 1.253 | 21.9 | -0.4 | 44.2 | 95.0 |
| linear5 | 2010-2019 | 1530 | 2.548 | 27.2 | -8.9 | 58.2 | 98.7 |
| linear5 | 2020-2021 | 303 | 1.477 | 22.4 | -12.7 | 61.4 | 96.7 |
| linear5 | 2022-2023 | 303 | 1.281 | 22.1 | -3.9 | 48.5 | 98.3 |
| loglinear5 | 2010-2019 | 1530 | 1.697 | 32.8 | -0.7 | 60.0 | 96.7 |
| loglinear5 | 2020-2021 | 303 | 1.566 | 26.7 | 0.7 | 57.1 | 96.4 |
| loglinear5 | 2022-2023 | 303 | 1.471 | 31.6 | 8.5 | 48.8 | 97.4 |
| mean5 | 2010-2019 | 1530 | 0.988 | 38.2 | -35.6 | 56.1 | 96.1 |
| mean5 | 2020-2021 | 303 | 0.990 | 43.7 | -42.8 | 50.8 | 95.7 |
| mean5 | 2022-2023 | 303 | 0.985 | 39.6 | -39.0 | 45.2 | 94.7 |
| persistence | 2010-2019 | 1530 | 1.000 | 26.6 | -20.1 | 57.1 | 96.4 |
| persistence | 2020-2021 | 303 | 1.000 | 29.6 | -27.4 | 56.4 | 97.4 |
| persistence | 2022-2023 | 303 | 1.000 | 22.6 | -16.1 | 44.2 | 95.7 |

## Early syphilis

| Method | Target years | Forecasts | Rel. WIS | MdAPE % | MdPE % | Cov. 50 % | Cov. 95 % |
|---|---|---|---|---|---|---|---|
| combination | 2010-2019 | 1530 | 1.948 | 25.6 | -17.3 | 61.4 | 98.5 |
| combination | 2020-2021 | 303 | 1.307 | 22.5 | -16.4 | 56.1 | 97.4 |
| combination | 2022-2023 | 303 | 1.157 | 19.1 | -10.4 | 50.2 | 97.0 |
| damped | 2010-2019 | 1530 | 1.256 | 24.1 | -13.1 | 60.9 | 96.1 |
| damped | 2020-2021 | 303 | 1.211 | 21.0 | -10.0 | 50.8 | 98.7 |
| damped | 2022-2023 | 303 | 1.265 | 20.5 | -3.0 | 47.5 | 96.0 |
| linear5 | 2010-2019 | 1530 | 4.149 | 23.9 | -10.5 | 59.3 | 98.8 |
| linear5 | 2020-2021 | 303 | 1.745 | 20.2 | -7.9 | 54.8 | 97.0 |
| linear5 | 2022-2023 | 303 | 1.318 | 19.2 | -2.6 | 53.8 | 97.4 |
| loglinear5 | 2010-2019 | 1530 | 1.850 | 29.9 | -1.7 | 56.5 | 96.1 |
| loglinear5 | 2020-2021 | 303 | 1.736 | 25.1 | 4.7 | 56.4 | 96.7 |
| loglinear5 | 2022-2023 | 303 | 1.462 | 25.4 | 6.2 | 54.8 | 96.4 |
| mean5 | 2010-2019 | 1530 | 1.019 | 40.0 | -38.1 | 55.2 | 95.6 |
| mean5 | 2020-2021 | 303 | 0.954 | 40.7 | -40.0 | 48.5 | 96.4 |
| mean5 | 2022-2023 | 303 | 1.029 | 38.0 | -35.1 | 46.5 | 94.7 |
| persistence | 2010-2019 | 1530 | 1.000 | 25.6 | -21.1 | 57.2 | 96.7 |
| persistence | 2020-2021 | 303 | 1.000 | 25.7 | -23.2 | 50.5 | 97.4 |
| persistence | 2022-2023 | 303 | 1.000 | 21.9 | -15.8 | 44.9 | 96.7 |

## Congenital syphilis

| Method | Target years | Forecasts | Rel. WIS | MdAPE % | MdPE % | Cov. 50 % | Cov. 95 % |
|---|---|---|---|---|---|---|---|
| combination | 2010-2019 | 1530 | 1.094 | 49.9 | -29.5 | 46.2 | 93.9 |
| combination | 2020-2021 | 303 | 0.974 | 48.9 | -43.3 | 45.5 | 95.4 |
| combination | 2022-2023 | 303 | 1.057 | 35.0 | -27.3 | 56.4 | 96.0 |
| damped | 2010-2019 | 1530 | 1.094 | 58.3 | -40.0 | 46.1 | 95.2 |
| damped | 2020-2021 | 303 | 1.015 | 52.0 | -47.7 | 42.2 | 93.4 |
| damped | 2022-2023 | 303 | 1.141 | 40.3 | -26.2 | 49.5 | 96.0 |
| linear5 | 2010-2019 | 1530 | 1.314 | 57.3 | -32.5 | 50.7 | 94.1 |
| linear5 | 2020-2021 | 303 | 0.996 | 46.8 | -40.6 | 48.5 | 96.4 |
| linear5 | 2022-2023 | 303 | 1.075 | 30.6 | -21.9 | 57.4 | 97.4 |
| loglinear5 | 2010-2019 | 1530 | 1.338 | 60.9 | -26.0 | 48.0 | 93.7 |
| loglinear5 | 2020-2021 | 303 | 1.235 | 55.4 | -24.2 | 42.2 | 93.7 |
| loglinear5 | 2022-2023 | 303 | 1.600 | 43.4 | 2.0 | 45.2 | 94.7 |
| mean5 | 2010-2019 | 1530 | 1.061 | 60.0 | -44.4 | 43.2 | 90.2 |
| mean5 | 2020-2021 | 303 | 1.200 | 71.4 | -71.4 | 22.4 | 84.5 |
| mean5 | 2022-2023 | 303 | 1.182 | 67.7 | -67.7 | 38.3 | 91.7 |
| persistence | 2010-2019 | 1530 | 1.000 | 50.0 | -33.3 | 46.7 | 94.4 |
| persistence | 2020-2021 | 303 | 1.000 | 52.6 | -50.0 | 36.3 | 89.8 |
| persistence | 2022-2023 | 303 | 1.000 | 42.7 | -41.8 | 54.1 | 95.7 |

Results by horizon are in `summary_by_indicator_period_horizon.csv`, by state in `summary_by_state.csv`, and for every single forecast in `scores_by_forecast.csv`.
