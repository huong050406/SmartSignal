<div align="center">

# SMARTSIGNAL

### Intelligent Stock Pattern Recognition & Technical Analysis System

**A quantitative technical analysis platform for the Vietnamese stock market.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Framework-Streamlit-FF4B4B.svg)](https://streamlit.io/)
[![Market](https://img.shields.io/badge/Market-Vietnam-DA251D.svg)](https://www.ssi.com.vn/)
[![Status](https://img.shields.io/badge/Status-Research%20%26%20Development-orange.svg)]()

</div>

---

## 1. Overview

**SmartSignal** is a Python-based stock market analysis and pattern recognition system designed to identify technical trading opportunities in the Vietnamese equity market.

The system focuses primarily on **chart pattern recognition**, while candlestick patterns serve as supplementary technical evidence.

Rather than relying on a single technical indicator, SmartSignal combines multiple analytical components, including:

- Historical OHLCV market data.
- Technical indicators and price structures.
- Candlestick and chart pattern recognition.
- Pattern confirmation and breakout analysis.
- Directional scoring and signal evaluation.
- Historical trade simulation and strategy research.
- Interactive visualization through Streamlit.

The project aims to build a structured analytical workflow that transforms historical market data into interpretable technical signals.

## 2. Core Objectives

SmartSignal is developed around five main objectives:

1. **Pattern Recognition:** Automatically identify technical patterns from historical stock price data.
2. **Signal Quality:** Evaluate pattern formation, confirmation, breakout conditions and supporting evidence.
3. **Market Coverage:** Focus on a manageable universe of 300 selected stocks to maintain practical scanning performance.
4. **Quantitative Evaluation:** Analyze historical signal performance using consistent simulation and risk metrics.
5. **Decision Support:** Present analytical results through an interactive dashboard to support further research and investment analysis.

## 3. System Architecture

SmartSignal is organized into a multi-stage analytical pipeline.

| Module | Main responsibility |
|---|---|
| D1 – Data | Market data collection, OHLCV normalization and integrity checks |
| D2 – Indicators | Technical indicator calculation |
| D3 – Patterns | Candlestick and chart pattern recognition |
| D4 – Academy | Pattern learning and reference information |
| D5 – Radar | Pattern monitoring and signal candidate management |
| D6 – Scoring | Directional scoring and decision evaluation |
| D7 – Trade Lab | Historical trade simulation and performance evaluation |
| D8 – Research | Additional analytical reports, validation and research tools |

The pipeline separates data processing, pattern detection, signal evaluation and historical performance analysis.

## 4. Pattern Recognition Engine

Pattern recognition is the central component of SmartSignal.

The system supports 32 technical pattern types, organized into two categories.

### S7 – Candlestick Patterns

Candlestick patterns are used as supplementary evidence to assess short-term price behavior and potential market reversals.

Examples include:

- Doji
- Hammer
- Hanging Man
- Inverted Hammer
- Shooting Star
- Bullish Engulfing
- Bearish Engulfing
- Morning Star
- Evening Star
- Piercing Pattern
- Dark Cloud Cover
- Bullish Harami
- Bearish Harami

### S8 – Chart Patterns

Chart patterns are the primary focus of the recognition engine.

Supported patterns include:

- Double Top / Double Bottom
- Triple Top / Triple Bottom
- Head and Shoulders
- Inverse Head and Shoulders
- Ascending Triangle
- Descending Triangle
- Symmetrical Triangle
- Rising Wedge / Falling Wedge
- Rectangle
- Bull Flag / Bear Flag
- Bull Pennant / Bear Pennant
- Cup and Handle
- Rounding Top / Rounding Bottom

### Pattern Status Management

The system tracks pattern development through several states:

| Status | Description |
|---|---|
| CANDIDATE | Pattern structure meets initial detection conditions |
| CONFIRMED | Pattern satisfies confirmation conditions |
| BREAKOUT_WEAK | Price breaks a boundary without sufficient volume evidence |
| INVALIDATED | Pattern structure or directional conditions are violated |
| EXPIRED | Pattern does not confirm within the permitted period |

Pattern availability and status are evaluated using historical price information and confirmation rules.

## 5. Directional Scoring & Signal Evaluation

SmartSignal includes a directional scoring component designed to evaluate bullish and bearish technical conditions.

The scoring process considers multiple sources of evidence, including:

- Pattern characteristics.
- Price structure.
- Technical indicators.
- Supporting candlestick evidence.
- Market direction and breakout conditions.

The system produces directional scores and corresponding decision classifications.

The scoring component is intended to support analytical filtering rather than guarantee future price movements.

## 6. Historical Trade Lab

The Trade Lab module evaluates historical confirmed pattern events through rule-based trade simulation.

Its main components include:

- Historical event selection.
- Entry and exit price determination.
- ATR-based stop-loss calculation.
- Risk/reward-based target calculation.
- Trading cost assumptions.
- Holding period measurement.
- Trade outcome classification.

### Performance Metrics

The research workflow evaluates strategies using metrics such as:

| Metric | Purpose |
|---|---|
| Win Rate | Percentage of profitable trades |
| Average Net Return | Average return after modeled trading costs |
| Profit Factor | Ratio of gross profits to gross losses |
| Maximum Loss | Assessment of downside exposure |
| R-Multiple | Return relative to initial modeled risk |
| Holding Period | Number of trading sessions per position |

Historical simulation is used to evaluate hypotheses and identify weaknesses in trading rules.

**Important:** Historical simulation does not represent actual executed trades. Results may differ from real-world performance due to liquidity, slippage, transaction costs, overlapping positions and market conditions.

## 7. Active Stock Universe

SmartSignal uses a selected universe of **300 Vietnamese listed stocks**.

The universe is designed to prioritize liquidity and practical scanning efficiency.

The stock selection covers:

- HOSE
- HNX
- UPCOM

The system uses a controlled universe rather than scanning every available historical symbol during normal operation.

This design helps reduce computational overhead and keeps the daily scanning workflow manageable.

## 8. Data Infrastructure

The project includes components for market data integration and processing.

Key components include:

- SSI market data integration.
- Historical OHLCV storage.
- Data normalization and validation.
- Technical indicator storage.
- Pattern event and status history.
- Historical trade simulation records.

The primary market data structure is based on:

- Open
- High
- Low
- Close
- Volume

Data integrity is an important part of the analytical workflow. Duplicate records, missing values and abnormal price movements should be reviewed before using the data in research.

## 9. Technology Stack

| Technology | Application |
|---|---|
| Python | Core development language |
| Pandas | Data processing and analysis |
| NumPy | Numerical computation |
| SQLite | Local analytical data storage |
| Streamlit | Interactive application interface |
| Plotly | Data visualization |
| Git / GitHub | Source code version control |

Additional dependencies are specified in `requirements.txt`.

## 10. Project Structure

```text
SmartSignal/
│
├── app.py
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
│
├── data/
│   └── Local databases and market data
│
├── scripts/
│   ├── daily_pipeline.py
│   ├── ssi_daily_sync.py
│   ├── indicators_day2.py
│   ├── patterns_day3.py
│   ├── radar_day5.py
│   ├── scores_day6.py
│   ├── trade_lab_day7.py
│   └── smart_radar_app.py
│
├── src/
│   ├── api/
│   ├── charts/
│   ├── finance/
│   └── services/
│
├── pages/
├── docs/
├── tests/
│
└── phase25_preview/
    ├── scripts/
    └── preview_entry.py
```

The `phase25_preview` directory contains preview and research-related components.

## 11. Installation & Setup

### Requirements

- Python 3.10 or later.
- Git.
- Windows or another Python-compatible environment.
- Access to the required market data source.
- Local market database for data-dependent functions.

### Step 1 – Clone the repository

```bash
git clone https://github.com/huong050406/SmartSignal.git
cd SmartSignal
```

### Step 2 – Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3 – Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4 – Configure environment variables

Create a local `.env` file based on the example:

```powershell
Copy-Item .env.example .env
```

Configure the required credentials and settings according to the corresponding integration modules.

Never commit API keys, passwords or other sensitive credentials to GitHub.

### Step 5 – Prepare local data

The market databases are intentionally excluded from the Git repository because of their size and local data requirements.

Prepare the required database and market data according to the project setup documentation before running data-dependent modules.

### Step 6 – Launch the application

```powershell
streamlit run scripts/smart_radar_app.py --server.port 8504
```

Open the local Streamlit address displayed in the terminal.

## 12. Research & Validation

SmartSignal includes separate audit and research scripts for evaluating different stages of the system.

Examples include:

- Data integrity audits.
- Universe coverage audits.
- Pattern quality audits.
- S7/S8 status transition audits.
- Directional scoring audits.
- Historical trade performance analysis.
- Risk and exit engine evaluation.
- Walk-forward validation.
- Out-of-sample robustness analysis.

The research process emphasizes:

1. Historical data consistency.
2. Chronological signal availability.
3. Avoidance of look-ahead bias.
4. Separation of training and testing periods.
5. Out-of-sample evaluation.
6. Risk-adjusted performance assessment.

Research results should be interpreted with attention to sample size, market regime changes and concentration of returns.

## 13. Current Development Scope

SmartSignal is an ongoing research and software development project.

Current development priorities include:

- Improving chart pattern recognition quality.
- Maintaining the 300-stock active universe.
- Improving signal scoring and confirmation logic.
- Reviewing historical simulation assumptions.
- Strengthening risk management evaluation.
- Improving Streamlit dashboard usability.
- Increasing data synchronization reliability.

The project may contain experimental, preview and research modules. Not every module should be considered production-ready.

## 14. Limitations & Disclaimer

SmartSignal is an independent technical analysis and quantitative research project.

It is designed for educational, analytical and decision-support purposes.

The system:

- Does not guarantee profitable trading outcomes.
- Does not provide certainty about future stock prices.
- May produce false or delayed technical signals.
- Depends on the quality and availability of historical market data.
- Uses simplified assumptions in historical trade simulations.
- Does not automatically account for every real-world execution constraint.

Users should conduct independent research and apply appropriate risk management before making investment decisions.

Nothing in this repository constitutes personalized investment advice.

## 15. Version Control

The source code is maintained through Git and GitHub.

Repository:

https://github.com/huong050406/SmartSignal

Local databases, credentials, temporary files and other excluded data are not part of the source code repository.

---

<div align="center">

### SMARTSIGNAL

**Pattern Recognition. Quantitative Research. Better Market Insights.**

Developed with Python for the Vietnamese stock market.

</div>
