# Baseline methods

All six methods use only the reported annual cases of the same state and indicator, up to and including the origin year. They are reference forecasts chosen to represent a range of transparent strategies: no change, averaging, additive and multiplicative trend, combination, and exponential smoothing with a damped trend. The general methods are standard (Hyndman and Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed.; Gardner and McKenzie 1985; Clemen 1989); the specific windows, transformations, grids and quantile rules below are choices made for this benchmark.

## Point forecasts

Let y(t) be the reported count for a state and indicator in year t, T the origin and h the horizon. The four five-year methods use y(T−4), …, y(T); persistence uses y(T) only; the damped trend uses every year from 2000 to T.

| Method | Point forecast for year T+h |
|---|---|
| `persistence` | y(T) |
| `mean5` | The average of y(T−4) … y(T) |
| `linear5` | Ordinary least-squares straight line through the five years, extended h years; negative values set to 0 |
| `loglinear5` | Straight line fitted to log(y + 1) over the five years, extended h years and converted back with exp(·) − 1 (no bias adjustment); negative values set to 0 |
| `combination` | The average of the four forecasts above |

A forecast is made only when every year of history a method needs is present, and the same rule is applied to all methods so that they cover the same forecasts. A missing year (for example Maryland 2021, which CDC flags as suppressed) therefore removes that state's forecasts from every origin whose history includes it. The five-year window is the same for every state and indicator and was not tuned against the scored years.

The straight lines are fitted with the closed-form least-squares formula in plain arithmetic, and logarithms and exponentials use Python's standard math library, to reduce numerical differences across computing environments.

## Damped trend

`damped` is Holt's linear method with a damped trend, applied to z(t) = log(y(t) + 1) using every year from 2000 up to the origin. With level ℓ, trend b, level weight α, trend weight β and damping factor φ < 1:

- level: ℓ(t) = α z(t) + (1 − α)(ℓ(t−1) + φ b(t−1))
- trend: b(t) = β (ℓ(t) − ℓ(t−1)) + (1 − β) φ b(t−1)
- forecast: ẑ(T+h) = ℓ(T) + (φ + φ² + … + φʰ) b(T), converted back with exp(·) − 1 (no bias adjustment); negative values set to 0.

The trend's contribution shrinks geometrically at each step ahead; with φ close to 1 the effect over three years is small. Damping does not stop the back-transformed forecast from being cut to zero, although it happens less often than for `linear5`.

The starting level is z(2000) and the starting trend z(2001) − z(2000). For each state, indicator and origin, α (0.1 to 0.9 in steps of 0.1), β (0.05, 0.1, 0.2, 0.3, 0.4 or 0.5) and φ (0.80, 0.85, 0.90, 0.95 or 0.98), 270 combinations, are chosen to minimise the sum of squared one-step errors z(t) − (ℓ(t−1) + φ b(t−1)) on the log scale, from 2002 to the origin. (From version 1.1.0 the 2001 error is left out, because the starting trend is built from 2001.) Its forecast quantiles are built in the same way as for the other methods. It is not part of `combination`.

The damped trend was added on 2 December 2026, the day of the first release, after the forecast ranges of `linear5` were found to be very wide (see `CHANGELOG.md`). Its results should be read as exploratory. Adding it did not change any other method: the other methods' forecasts and quantiles do not depend on it.

## Forecast ranges (quantiles)

For each method, indicator and horizon, the forecast range at origin T is built from that method's own earlier errors:

1. For every earlier forecast by the same method, for the same indicator and horizon, whose target year is T or earlier (so the outcome was already known at T) and within the latest 10 target years (T−9 to T), compute the error e = log((reported + 1) / (forecast + 1)). Positive e means the forecast was too low. (The percentage error in the results has the opposite sign: negative means too low.)
2. Pool these errors across all states and take their 23 empirical quantiles e_q (NumPy's default linear interpolation).
3. Apply them to the new point forecast: quantile q = max(0, (point + 1) × exp(e_q) − 1).

Adding 1 allows zero counts and puts errors from states of very different size on a common relative scale; it makes errors for very small counts large.

Quantiles are made only when at least 30 earlier errors are available. In practice each pooled set has between 51 (one year of errors) and 510 (ten years) errors, so the first usable origins are 2005 (1 year ahead), 2006 (2 years) and 2007 (3 years), and 2010 is the first target year with all three horizons. The extreme quantiles (1% and 99%) rest on only a few errors.

Because the errors were not forced to have a median of zero, the median of a forecast's quantiles (q0.5) can differ from its point forecast: if a method was usually too low, its whole range is shifted upward. The percentage errors in the results use the point forecast; WIS and coverage use the quantiles.

The `combination` method's quantiles are the equal-weight average of the four component methods' quantiles (quantile averaging).

Pooling across states keeps the ranges stable, but each state's range then has the same width in relative terms whatever that state's own history, and an extreme error in one state (for example a `linear5` forecast cut to zero while hundreds of cases were reported) widens the ranges for every state while it stays in the 10-year window.

## Why these methods

- Persistence is the usual simple reference: "same as last year".
- The five-year mean tests whether smoothing out year-to-year noise helps.
- The two trend methods test whether recent direction carries forward, in absolute and in percentage terms.
- The combination tests whether averaging simple forecasts helps, which it often does in other forecasting settings.
- The damped trend tests whether recent direction helps if it is allowed to fade, a widely used and often hard-to-beat reference in forecasting.

None of the methods adjusts for testing volume, policy changes, reporting changes or the COVID-19 pandemic. That is deliberate: they are reference levels of performance for more complex methods to be compared with.
