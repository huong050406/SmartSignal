# SmartSignal – Research Methodology and Limitations

## 1. Research Scope

SmartSignal studies technical chart structures and historical signal outcomes in the Vietnamese stock market.

The research workflow covers:

- Historical OHLCV data.
- Technical indicators.
- Pivot and divergence events.
- S7/S8 chart-pattern recognition.
- Multi-factor signal evaluation.
- Historical event-level trade simulation.
- Data and process auditing.

The system is designed for educational and analytical research, not automated execution of live trading orders.

## 2. Pattern Recognition Scope

The main recognition scope consists of 32 patterns:

- 19 S8 patterns.
- 13 S7 patterns.

The Pattern Academy educational catalog contains 68 entries:

| Group | Count |
|---|---:|
| Official S8 | 19 |
| Extended S8 research | 24 |
| Advanced | 15 |
| Harmonic learning group | 10 |
| Total | 68 |

These categories have different implementation statuses.

A pattern appearing in an educational catalog must not automatically be interpreted as an active production detector.

Pattern recognition should be evaluated using:

- Correctness of structural conditions.
- Timing of detection and confirmation.
- False-positive and false-negative cases.
- Stability across different stocks and market regimes.
- Availability of sufficient historical observations.

## 3. Technical Indicators and Pattern Events

D2 derives technical information from historical market data.

D3 uses price structures and related technical events to identify pattern candidates and track their status.

A candidate, forming or confirmed status represents a processing state. It should not be interpreted as a guaranteed forecast.

Historical event dates and confirmation dates must be distinguished when analyzing performance.

## 4. D6 – Multi-factor Signal Evaluation

D6 evaluates signals using technical conditions and supporting information.

The output includes score and decision information.

Important interpretation principles:

- A score is a ranking or evaluation measure, not a probability unless explicitly calibrated.
- A decision label is conditional on the implemented rules.
- Confluence between patterns does not prove that a future move will occur.
- Historical evaluation should use only information available as of the signal date.

## 5. D7 – Historical Event-level Simulation

The documented D7 simulation uses historical confirmed events and evaluates the D6 logic as of each confirmation date.

### 5.1 Entry and Exit Assumptions

| Parameter | Assumption |
|---|---|
| Entry timing | Next trading session open |
| Stop distance | 1.5 × ATR |
| Reward/risk ratio | 2.0 |
| Target distance | 3.0 × ATR |
| Maximum holding period | 20 trading sessions |
| Transaction cost | 10 basis points per side |
| Same-bar stop and target | Stop-first |
| Gap beyond stop/target | Execution modeled at the opening price |
| Completed horizon | Exit at final horizon close |

These are research assumptions implemented in the D7 simulation. They are not broker execution guarantees.

### 5.2 Historical Information Controls

The documented D7 design:

- Evaluates D6 using information available at the confirmation date.
- Uses divergence events confirmed no later than the signal date.
- Enters at the next session open.
- Excludes incomplete future horizons or marks them as censored.
- Resolves same-bar stop/target ambiguity conservatively using stop-first.

These controls reduce specific forms of look-ahead bias. They do not prove that every upstream data field or corporate-action adjustment is free of bias.

### 5.3 Event-level, Not Portfolio-level

D7 evaluates individual historical events.

It does not constitute a complete portfolio simulation because:

- Trades may overlap.
- Capital allocation is not fully modeled.
- Portfolio-level exposure and buying-power constraints are not represented.
- Market impact and realistic slippage are not fully modeled.
- Hypothetical short-side trades are not equivalent to ordinary Vietnamese spot-market execution.

Therefore, event-level returns must not be presented as compounded portfolio returns.

## 6. Performance Metrics

### Win Rate

The proportion of completed simulated trades with positive net returns.

### Average Net Return

The arithmetic average of net return across the included trades.

It is not the cumulative return of a portfolio.

### Average R

The average result expressed in units of initial risk.

It should be interpreted separately from percentage return.

### Profit Factor

Gross positive trade results divided by the absolute value of gross negative trade results.

A value above 1 indicates that gross gains exceed gross losses in the evaluated sample. It does not establish future profitability.

## 7. Data Quality and Audit

D8 is used to examine data and processing consistency.

Audit results should be recorded with:

- Audit date.
- Latest available market-data date.
- Database snapshot or version.
- Number of checks.
- Number of failures.
- Relevant report files.

A successful audit means the tested conditions passed for that particular snapshot. It does not prove that all market data are error-free or that every pattern is economically meaningful.

## 8. Known Research Limitations

### Market Data

- Historical data quality depends on the data provider.
- Corporate-action and adjusted-price treatment must be verified.
- Missing sessions and incomplete histories may affect calculations.
- Historical data snapshots can differ between runs.

### Pattern Recognition

- Technical pattern definitions involve modeling choices.
- Candidate and confirmed events may behave differently.
- Recognition accuracy requires independent labeled validation.
- A larger pattern catalog does not automatically imply better predictive performance.

### Historical Simulation

- Results depend on entry, stop, target, horizon and cost assumptions.
- Transaction fees and taxes may differ from actual trading costs.
- Slippage and liquidity constraints are not fully represented.
- Event-level simulations do not represent a complete portfolio.
- Historical performance does not guarantee future outcomes.

## 9. Reporting Standards

When publishing results, always state:

1. The data period and as-of date.
2. The number of included observations.
3. The event inclusion and exclusion rules.
4. The entry and exit assumptions.
5. The transaction-cost assumptions.
6. Whether results are event-level or portfolio-level.
7. Known data and methodology limitations.

Do not publish undated performance figures as if they were current results.

## 10. Research Disclaimer

SmartSignal is an academic and personal research project. Its outputs are intended for technical analysis education and historical research.

They are not personalized investment recommendations, guaranteed forecasts or instructions to execute trades.
