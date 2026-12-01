<div align="center">

# SMARTSIGNAL

### Intelligent Stock Pattern Recognition & Quantitative Analysis

An integrated technical analysis and stock market research platform for Vietnam's equity market.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![Market](https://img.shields.io/badge/Market-Vietnam-red)
![Development](https://img.shields.io/badge/Status-Research%20%26%20Development-orange)

**Pattern Recognition | Technical Analysis | Signal Scoring | Risk Evaluation**

</div>

---

## 1. Project Overview

SmartSignal is a Python-based stock market analysis platform developed to identify, evaluate and visualize technical trading patterns in the Vietnamese stock market.

The project combines historical market data, technical indicators, candlestick analysis, chart pattern recognition, directional scoring and historical trade simulation into an integrated analytical workflow.

Its central design principle is:

**Chart patterns are the primary analytical signals, while candlestick patterns and technical indicators provide supplementary evidence.**

SmartSignal is designed to support systematic market observation and quantitative research rather than rely exclusively on individual technical indicators.

### Key objectives

- Automate the detection of technical chart patterns.
- Evaluate pattern formation and confirmation.
- Analyze bullish and bearish market conditions.
- Provide structured directional scoring.
- Evaluate historical trading signals using consistent risk assumptions.
- Present analytical information through an interactive dashboard.
- Support reproducible research and technical audits.

## 2. System Architecture

SmartSignal follows a staged analytical architecture, from market data synchronization to research validation.

| Stage | Module | Main functionality |
|---|---|---|
| D1 | Market Data | SSI data integration and OHLCV synchronization |
| D2 | Technical Indicators | EMA, RSI, MACD, ATR, RVOL and related indicators |
| D3 | Pattern Recognition | Detection of 32 S7/S8 technical patterns |
| D4 | Pattern Academy | Historical pattern evaluation and educational reference |
| D5 | Smart Radar | Pattern monitoring and status management |
| D6 | Directional Scoring | Bullish/bearish scoring and decision classification |
| D7 | Trade Lab | Historical event-level trade simulation |
| D8 | Research Audit | Integration checks, consistency validation and audit reports |

The pipeline is designed to preserve chronological information and separate historical analytical evidence from information that would not have been available at the original signal date.

## 3. Pattern Recognition Engine

Pattern recognition is the core analytical component of SmartSignal.

The implementation in `scripts/patterns_day3.py` defines 32 pattern detectors, divided into two groups.

### S8 – Chart Patterns

Chart patterns are the primary focus of SmartSignal.

The supported pattern families include:

- Double Top and Double Bottom
- Triple Top and Triple Bottom
- Head and Shoulders
- Inverse Head and Shoulders
- Ascending Triangle
- Descending Triangle
- Symmetrical Triangle
- Rectangle
- Bull Flag and Bear Flag
- Bull Pennant and Bear Pennant
- Rising Wedge and Falling Wedge
- Cup and Handle
- Rounding Top and Rounding Bottom

### S7 – Candlestick Patterns

Candlestick patterns provide supplementary evidence for price action analysis.

The supported patterns include:

- Doji
- Hammer
- Inverted Hammer
- Hanging Man
- Shooting Star
- Bullish Engulfing
- Bearish Engulfing
- Bullish Harami
- Bearish Harami
- Morning Star
- Evening Star
- Piercing Pattern
- Dark Cloud Cover

### Pattern Processing

The pattern engine incorporates:

- Historical OHLCV data.
- Pivot and swing-point information.
- Price structure and geometric conditions.
- Pattern formation and confirmation dates.
- Duplicate event filtering.
- Historical pattern status tracking.

Pattern detection is rule-based and remains subject to further validation against actual chart structures.

## 4. Smart Radar & Interactive Dashboard

The main application is implemented in:

`scripts/smart_radar_app.py`

The dashboard integrates four major analytical areas.

### 4.1 Smart Radar

Monitors detected technical patterns and their development status.

Users can examine:

- Stock symbols.
- Pattern categories.
- Pattern confirmation status.
- Bullish and bearish directions.
- Technical supporting evidence.
- Directional scores.

### 4.2 Chart Analyzer

Provides detailed technical chart analysis through:

- Historical candlestick charts.
- EMA indicators.
- RSI and MACD.
- Pivot information.
- Technical pattern visualization.
- Supporting evidence and scoring explanations.

### 4.3 Pattern Academy

Provides historical pattern examples and educational information.

The module supports pattern review, historical evaluation and visual interpretation.

### 4.4 Trade Lab

Provides historical event-level trading simulations and analytical performance statistics.

The module is intended for research and evaluation, not automatic order execution.

## 5. Directional Scoring – D6

The D6 engine evaluates bullish and bearish technical conditions.

Its implementation is located in:

`scripts/scores_day6.py`

The scoring framework considers several analytical components:

- Pattern direction and characteristics.
- EMA20 and EMA50.
- RSI14.
- MACD and MACD signal.
- Relative volume (RVOL20).
- Confirmed RSI and MACD divergence.
- Supporting candlestick evidence.

The system produces directional scores and decision classifications:

- MUA – Bullish decision.
- BAN – Bearish decision.
- CHO – Wait for additional confirmation.

The scoring framework uses rule-based conditions. A higher score does not guarantee a profitable trading outcome.

## 6. Trade Lab & Risk Evaluation – D7

The D7 engine is implemented in:

`scripts/trade_lab_day7.py`

It evaluates historical confirmed pattern events through rule-based trade simulations.

### Simulation methodology

| Parameter | Configuration |
|---|---|
| Entry | Open of the next trading session |
| Stop Loss | 1.5 × ATR14 |
| Take Profit | 2R |
| Maximum Holding Period | 20 trading sessions |
| Transaction Cost | 10 bps per side |
| Same-bar Stop/Target | Stop-first assumption |
| Incomplete Horizon | Excluded as censored |

### Exit conditions

The engine identifies several possible exit outcomes:

- STOP
- STOP_GAP
- TARGET
- TARGET_GAP
- TIME_EXIT
- CENSORED

Gap exits are modeled at the opening price rather than assuming execution at the stop or target threshold.

### Performance evaluation

The research module evaluates:

- Number of completed trades.
- Net win rate.
- Average net return.
- Profit factor.
- R-multiple distribution.
- Holding period.
- Exit reason distribution.
- Historical performance by year and pattern.

D7 uses event-level simulations. Overlapping trades are possible, and the output is not a portfolio equity curve.

Downside signals are modeled as hypothetical short exposure. They should not be interpreted as proof that short selling is executable in the Vietnamese spot equity market.

## 7. Market Data Infrastructure

SmartSignal uses SQLite as its local analytical database.

The SSI integration is implemented through:

- `scripts/ssi_daily_sync.py`
- `src/ssi_client.py`
- `src/download_ohlcv.py`

The SSI synchronization module supports:

- Authentication checks.
- Data availability checks.
- OHLCV retrieval.
- Controlled historical data synchronization.
- Database backup before applying updates.

The system uses daily OHLCV data:

- Open
- High
- Low
- Close
- Volume

API credentials are configured through environment variables:

- `SSI_API_KEY`
- `SSI_API_SECRET`

Credentials must never be committed to the public repository.

## 8. Daily Pipeline – D1 to D8

The orchestration module is:

`scripts/daily_pipeline.py`

It provides three operating modes.

### Status – Read-only inspection

```powershell
python -m scripts.daily_pipeline --status
```

### Apply – Synchronization and pipeline processing

```powershell
python -m scripts.daily_pipeline --apply
```

This mode can synchronize SSI market data and rebuild downstream analytical outputs when required.

### Rebuild – Recalculate from existing data

```powershell
python -m scripts.daily_pipeline --rebuild
```

This mode rebuilds analytical stages using existing SQLite market data without calling the SSI synchronization process.

**Important:** Apply and rebuild are data-modifying operations. Always maintain a database backup and review the pipeline state before execution.

## 9. Research & Quality Assurance

SmartSignal includes dedicated audit modules for validating different components.

| Audit module | Purpose |
|---|---|
| `audit_day2.py` | Technical indicator checks |
| `audit_patterns_day3.py` | Pattern detection validation |
| `audit_patterns_full32.py` | Full pattern coverage review |
| `audit_academy_day4.py` | Pattern Academy validation |
| `audit_day5.py` | Radar consistency |
| `audit_day6.py` | Directional scoring validation |
| `audit_day7.py` | Trade simulation validation |
| `audit_day8.py` | Integrated system audit |
| `audit_ssi_daily_sync.py` | SSI synchronization checks |

### D8 Integration Audit

Run the standard audit:

```powershell
python -m scripts.audit_day8
```

Run the extended audit:

```powershell
python -m scripts.audit_day8 --full
```

The audit generates:

- `data/reports/day8_audit.json`
- `data/reports/day8_audit.md`

The audit is designed to check database integrity, analytical relationships and downstream consistency.

A technical PASS does not establish that every detected pattern is correct or that the trading strategy is profitable.

## 10. Technology Stack

| Technology | Application |
|---|---|
| Python | Core application and analytical logic |
| Pandas | Data processing |
| NumPy | Numerical calculations |
| SQLite | Local analytical database |
| Streamlit | Interactive dashboard |
| Plotly | Financial chart visualization |
| Requests | API communication |
| WebSocket Client | Market data integration support |
| Pytest | Testing framework |
| Git / GitHub | Source code management |

## 11. Project Structure

```text
SmartSignal/
│
├── app.py
├── README.md
├── README.txt
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/                       # Local databases and reports
│
├── scripts/
│   ├── daily_pipeline.py
│   ├── ssi_daily_sync.py
│   ├── indicators_day2.py
│   ├── patterns_day3.py
│   ├── academy_day4_fixed.py
│   ├── radar_day5.py
│   ├── scores_day6.py
│   ├── trade_lab_day7.py
│   ├── audit_day8.py
│   ├── smart_radar_app.py
│   ├── pattern_education.py
│   ├── pattern_plot.py
│   └── ...
│
├── src/
│   ├── api/
│   ├── charts/
│   ├── finance/
│   ├── services/
│   ├── download_ohlcv.py
│   └── ssi_client.py
│
├── pages/
├── docs/
├── tests/
│
└── phase25_preview/
    ├── preview_entry.py
    └── scripts/
        └── Research and preview modules
```

Local market databases and generated reports are excluded from source control.

## 12. Installation

### Requirements

- Python 3.10 or later.
- Git.
- Windows or a compatible Python environment.
- SSI FastConnect credentials for SSI synchronization.
- Prepared local SQLite database for data-dependent features.

### Step 1 – Clone the repository

```bash
git clone https://github.com/huong050406/SmartSignal.git
cd SmartSignal
```

### Step 2 – Create a virtual environment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Step 3 – Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 4 – Configure environment variables

```powershell
Copy-Item .env.example .env
```

Configure the required SSI credentials in the local `.env` file.

### Step 5 – Prepare the local database

The database is not distributed through GitHub because of its size and local data requirements.

Prepare `data/smartsignal.db` using the project's data setup and synchronization procedures before running database-dependent modules.

### Step 6 – Launch SmartSignal

```powershell
python -m streamlit run scripts/smart_radar_app.py --server.port 8504
```

Open the local URL displayed in the terminal.

## 13. Current Development Scope

SmartSignal is an ongoing software development and quantitative research project.

Current development areas include:

- Improving S7/S8 pattern detection.
- Validating geometric pattern boundaries.
- Improving directional scoring.
- Reviewing historical signal quality.
- Evaluating risk and exit configurations.
- Strengthening walk-forward and out-of-sample research.
- Improving SSI synchronization reliability.
- Refining dashboard usability and analytical explanations.

Experimental and preview components are maintained separately from the main application workflow.

## 14. Limitations

Several limitations must be considered when interpreting the system's results:

1. Pattern recognition is rule-based and requires further visual and statistical validation.
2. Historical SSI data may require additional verification regarding corporate-action adjustments.
3. Directional scoring represents predefined analytical rules, not a predictive guarantee.
4. Historical simulation uses simplified execution and transaction-cost assumptions.
5. The Trade Lab does not simulate a fully capital-constrained portfolio.
6. Liquidity, slippage, bid-ask spread, taxes and position correlation may affect real execution.
7. Historical performance may vary substantially across market regimes.

## 15. Disclaimer

SmartSignal is an independent software development and quantitative research project.

It is intended for educational, analytical and decision-support purposes.

The project does not:

- Guarantee investment returns.
- Guarantee the accuracy of technical patterns.
- Predict stock prices with certainty.
- Execute actual brokerage orders.
- Replace independent financial analysis or risk management.

All historical backtest results are hypothetical and do not represent actual trading performance.

Nothing in this repository constitutes personalized investment advice.

---

## Repository

**GitHub:** https://github.com/huong050406/SmartSignal

<div align="center">

**SMARTSIGNAL**

*Pattern Recognition. Quantitative Research. Risk-Aware Analysis.*

Developed with Python for the Vietnamese equity market.

</div>
