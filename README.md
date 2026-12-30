# Stock Intelligence

### Multi-Market Equity Research & Financial Analytics Terminal

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Plotly](https://img.shields.io/badge/Plotly-Visualization-3F4F75)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458)
![Market Coverage](https://img.shields.io/badge/Markets-India%20%7C%20USA-green)

## Overview

Stock Intelligence is an interactive financial research terminal for Indian and US equity markets. It integrates historical market data, technical analysis, company fundamentals, macroeconomic market snapshots and financial news into a unified dashboard.

Built with Python, Streamlit and Plotly, the application demonstrates end-to-end financial data ingestion, numerical computation, interactive visualization and modular software engineering without requiring a paid API key.

## Key Features

- **Multi-market coverage:** Curated NSE and NASDAQ/NYSE watchlists, custom ticker search and BSE ticker support.
- **Market overview:** NIFTY 50, SENSEX, S&P 500, NASDAQ and USD/INR snapshots.
- **Technical analysis:** Interactive candlestick charts, volume, moving averages, Bollinger Bands, RSI and MACD.
- **Fundamental analysis:** Valuation multiples, profitability, leverage, cash flow and company profiles.
- **News wire:** Up to six recent company-related headlines, when available.
- **Data export:** Download historical OHLCV data and computed indicators as CSV.
- **Performance optimization:** Time-based caching and manual cache refresh.
- **Terminal-style interface:** Custom CSS, configurable chart overlays and automatic INR/USD currency formatting.

## Market Coverage

| Market | Example tickers |
|---|---|
| NSE | RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS |
| BSE | TCS.BO |
| US equities | AAPL, NVDA, MSFT, GOOGL, AMZN, TSLA, META |
| Market indices | ^NSEI, ^BSESN, ^GSPC, ^IXIC |
| Foreign exchange | INR=X |

## Technical Indicators

| Indicator | Configuration |
|---|---|
| Simple Moving Average | 20 and 50 periods |
| Exponential Moving Average | 20 periods, computed in the data pipeline |
| Bollinger Bands | 20 periods, 2 standard deviations |
| Relative Strength Index | 14 periods, rolling-average implementation |
| MACD | 12, 26, 9 periods, including signal and histogram |

Available historical ranges: 1 month, 3 months, 6 months, 1 year (daily bars), and 5 years (weekly bars).

## Fundamental Analytics

| Valuation & Trading | Financial Health |
|---|---|
| Market capitalization | Total revenue |
| Trailing and forward P/E | EBITDA |
| Price-to-book ratio | Profit and operating margins |
| Dividend yield | Return on equity |
| Beta | Debt-to-equity ratio |
| 52-week high and low | Free cash flow |
| Trading volume | Business summary |

## System Architecture

```mermaid
flowchart TD
    A[Yahoo Finance via yfinance] --> B[Data Ingestion and Caching]
    B --> C[OHLCV Processing]
    B --> D[Fundamentals and News]
    B --> E[Macro Market Snapshots]
    C --> F[Technical Indicator Engine]
    F --> G[Plotly Visualization]
    G --> H[Streamlit Dashboard]
    D --> H
    E --> H
    F --> I[CSV Export]
    I --> H
```

Market history and macro snapshots are cached for 300 seconds. Fundamentals and news are cached for 900 seconds. The user can clear cached data through the dashboard.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Interactive dashboard and caching |
| yfinance | Market data, fundamentals and news retrieval |
| Pandas | Time-series processing and tabular analytics |
| NumPy | Numerical computation |
| Plotly | Interactive financial visualization |
| CSS | Custom terminal styling |
| Pytest | Automated testing |

## Project Structure

```text
stock-intelligence/
├── .streamlit/
│   └── config.toml
├── assets/
│   └── style.css
├── data/
│   └── sample_data.csv
├── src/
│   ├── __init__.py
│   ├── charts.py
│   └── data_loader.py
├── tests/
│   └── test_data_loader.py
├── app.py
├── requirements.txt
└── README.md
```

## Getting Started

Python 3.12 is recommended. An internet connection is required for market data retrieval.

```bash
git clone https://github.com/codesbyrajkumar/stock-intelligence.git
cd stock-intelligence
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows, activate the environment with `.venv\Scripts\activate` instead.

Alternatively, using uv:

```bash
uv venv --python 3.12
uv pip install -r requirements.txt
uv run --no-project streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Usage

1. Select the Indian or US market in the sidebar.
2. Choose a watchlist security or enter a custom ticker.
3. Select a historical range and technical overlays.
4. Explore the Technical Chart, Fundamentals, News Wire and Raw OHLCV tabs.
5. Export the processed dataset as CSV for further research.

## Testing

```bash
python -m pip install pytest
python -m pytest -v
```

The test suite covers currency detection, Indian equity data retrieval, US equity data retrieval and indicator column generation. Market data tests require internet access and depend on Yahoo Finance availability.

## Deployment

The application is designed for Streamlit Community Cloud.

| Setting | Value |
|---|---|
| Repository | codesbyrajkumar/stock-intelligence |
| Branch | main |
| Entry point | app.py |
| Recommended Python version | 3.12 |
| API credentials | None required |

Ensure `requirements.txt` is committed at the repository root and all runtime dependencies install successfully. If `yfinance` fails to import, inspect the full build logs and verify the selected Python environment.

**Deployment status:** Local execution instructions are provided; public cloud deployment is not yet verified.

## Limitations

- Yahoo Finance data may be delayed, incomplete, rate-limited or unavailable. This is not an exchange-certified real-time feed.
- Financial metrics and news availability vary by security.
- Rolling indicators require sufficient historical observations; weekly intervals represent weeks rather than days.
- The current implementation does not include trade execution, backtesting, portfolio optimization or predictive machine learning.
- The bundled sample CSV is currently empty; the application retrieves data from Yahoo Finance.

## Future Enhancements

- Multi-asset comparison and equity screening
- Portfolio analytics and risk metrics
- Financial statement history and valuation models
- Strategy backtesting and benchmark comparison
- Persistent market data storage and expanded offline testing

## Disclaimer

This project is intended for educational, financial research and software engineering demonstration purposes. It does not provide investment advice or trading recommendations. Verify financial data independently before making investment decisions.

## Author

**Raj Kumar**

- GitHub: [codesbyrajkumar](https://github.com/codesbyrajkumar)
- LinkedIn: [Raj Kumar](https://www.linkedin.com/in/raj-kumar15/)

---

Built at the intersection of financial markets, data analytics and software engineering.
