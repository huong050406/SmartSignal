# SmartSignal – System Architecture

## 1. Architecture Overview

SmartSignal is organized as a modular financial-data processing and analysis system.

The primary data flow is:

```text
SSI FastConnect
      |
      v
D1 – Data Collection and Storage
      |
      v
SQLite Database
      |
      +--> D2 – Technical Indicators
      |
      +--> D3 – Pattern Recognition
                 |
                 v
          D4 – Pattern Academy
                 |
                 v
          D5 – Smart Radar / Chart Analyzer
                 |
                 v
          D6 – Signal Evaluation
                 |
                 v
          D7 – Historical Trade Lab
                 |
                 v
          D8 – Data and Process Audit
                 |
                 v
          Streamlit User Interface
```

The diagram describes the logical processing flow. Individual scripts may read shared SQLite tables and do not necessarily execute as a single synchronous process.

## 2. Technology Layers

### 2.1 Data Source Layer

SSI FastConnect provides the market data used by the project.

Credentials are supplied through local environment variables. They must not be embedded in source code or committed to Git.

### 2.2 Data Processing Layer

Python scripts perform data collection, normalization, indicator calculation, pattern recognition, scoring and historical simulation.

Pandas and NumPy support tabular and numerical operations.

### 2.3 Storage Layer

SQLite stores historical price data and derived analytical records.

The project report identifies the following important data entities:

| Table | Purpose |
|---|---|
| `daily_bars` | Daily OHLCV records |
| `daily_indicators` | Technical indicator values |
| `pivot_events` | Pivot events |
| `divergence_events` | Divergence events |
| `pattern_events` | Detected pattern events |
| `pattern_status_history` | Pattern status history |
| `academy_evaluations` | Pattern learning and evaluation records |
| `signal_scores_day6` | D6 signal evaluation |
| `trade_lab_day7` | D7 historical simulation results |

Additional tables may exist in the local database. The table list above is not an exhaustive database schema.

### 2.4 Presentation Layer

Streamlit provides the interactive application.

The current demonstration entry point is:

```text
phase25_preview/preview_entry.py
```

It loads the application module from:

```text
phase25_preview/scripts/smart_radar_app.py
```

## 3. Processing Stages

| Stage | Responsibility | Main output |
|---|---|---|
| D1 | SSI data collection and management | OHLCV data |
| D2 | Indicators, Pivot and divergence | Technical events |
| D3 | S7/S8 pattern recognition | Pattern events and status |
| D4 | Pattern Academy | Learning and evaluation data |
| D5 | Radar and Chart Analyzer | Screening and chart analysis |
| D6 | Multi-factor signal scoring | Scores and decisions |
| D7 | Historical trade simulation | Event-level trade results |
| D8 | Data and processing audit | Audit reports |

### D1 – Data

Collects and manages market data from SSI FastConnect.

The data layer provides the historical OHLCV foundation for downstream processing.

### D2 – Technical Indicators

Calculates technical indicators and derives Pivot and divergence events.

### D3 – Pattern Recognition

Detects and tracks S7/S8 chart-pattern events.

The main recognition scope is 32 patterns: 19 S8 and 13 S7.

### D4 – Pattern Academy

Organizes historical pattern examples and learning-oriented evaluations.

The educational catalog includes additional research and advanced pattern groups. Their presence in the catalog does not imply that all patterns are production recognition algorithms.

### D5 – Smart Radar and Chart Analyzer

Provides stock screening, signal observation and chart-level analysis.

### D6 – Signal Evaluation

Combines technical information into signal scores and decision states.

D6 is an evaluation framework, not a guarantee of future price direction.

### D7 – Trade Lab

Evaluates historical confirmed events through an event-level simulation process.

Its assumptions and limitations are documented in [METHODOLOGY.md](METHODOLOGY.md).

### D8 – Audit

Checks consistency and data quality across the processing workflow.

Audit results must be associated with the database snapshot and date on which they were generated.

## 4. Daily Pipeline

The daily pipeline coordinates downstream processing stages and provides status, apply and rebuild modes.

Run from the preview project directory:

```powershell
python -m scripts.daily_pipeline --status
python -m scripts.daily_pipeline --apply
python -m scripts.daily_pipeline --rebuild
```

The pipeline implementation documents preflight checks, SQLite backup handling, fail-fast behavior and downstream stale-state handling.

Do not run rebuild merely to start the application. Use it only when a rebuild is required.

## 5. Design Principles

- Separate raw market data from derived analytical records.
- Preserve traceability of historical events.
- Avoid using future information as a feature at the signal date.
- Keep data collection separate from presentation.
- Use explicit local configuration for credentials.
- Back up SQLite before important data changes.
- Report analytical limitations instead of overstating model performance.

## 6. Reproducibility

A reproducible result requires:

1. The same input database snapshot.
2. The same source-code version.
3. The same analysis parameters.
4. The same processing sequence.
5. The same exclusion and simulation rules.

A source-code commit alone is not sufficient to reproduce results if the corresponding local database snapshot is unavailable.
