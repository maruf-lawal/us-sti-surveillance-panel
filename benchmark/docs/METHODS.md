# Baseline methods

All five methods use only the reported annual cases of the same state and infection, up to and including the origin year. They are standard reference forecasts, chosen because they are simple, transparent and widely used as yardsticks in forecasting.

## Point forecasts

Let y(T−4), …, y(T) be the latest five years of reported cases at origin T, and h the horizon.

| Method | Point forecast for year T+h |
|---|---|
| `persistence` | y(T) |
| `mean5` | The average of y(T−4) … y(T) |
| `linear5` | Ordinary least-squares straight line through the five years, extended h years; negative values set to 0 |
| `loglinear5` | Straight line fitted to log(y + 1) over the five years, extended h years and converted back (exp(·) − 1); negative values set to 0 |
| `combination` | The average of the four forecasts above |

A forecast is made only when all five years of history are present.

## Forecast ranges (quantiles)

For each method, infection and horizon, the forecast range at origin T is built from that method's own earlier errors:

1. For every earlier forecast whose target year is T or earlier (so the outcome was already known at T), and within the latest 10 target years, compute the error e = log((reported + 1) / (forecast + 1)).
2. Pool these errors across all states and take their 23 quantiles.
3. Apply them to the new point forecast: quantile = (point + 1) × exp(error quantile) − 1, with negative values set to 0.

A range is only made once at least 30 earlier errors are available. This makes the first usable origins 2005 (1 year ahead), 2006 (2 years) and 2007 (3 years). The `combination` method's quantiles are the average of the four methods' quantiles.

Pooling across states keeps the ranges stable but means each state's range has the same width in relative terms, whatever that state's own history.

## Why these methods

- Persistence is the usual minimum standard: a method that cannot beat "same as last year" adds little.
- The five-year mean tests whether smoothing out year-to-year noise helps.
- The two trend methods test whether recent direction carries forward, in absolute and in percentage terms.
- The combination tests whether averaging simple forecasts helps, which it often does in other forecasting settings.

None of the methods adjusts for testing volume, policy changes, reporting changes or the COVID-19 pandemic. That is deliberate: they set a floor, not a ceiling.
