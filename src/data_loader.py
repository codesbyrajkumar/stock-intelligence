import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

# Curated watchlists for quick switching
WATCHLISTS = {
    "India (NSE)": {
        "Reliance Industries": "RELIANCE.NS",
        "TCS": "TCS.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Infosys": "INFY.NS",
        "ICICI Bank": "ICICIBANK.NS",
        "Bharti Airtel": "BHARTIARTL.NS",
        "Tata Motors": "TATAMOTORS.NS",
        "NIFTY 50 Index": "^NSEI",
    },
    "US (NASDAQ / NYSE)": {
        "Apple": "AAPL",
        "NVIDIA": "NVDA",
        "Microsoft": "MSFT",
        "Alphabet": "GOOGL",
        "Amazon": "AMZN",
        "Tesla": "TSLA",
        "Meta Platforms": "META",
        "S&P 500 Index": "^GSPC",
    },
}

MACRO_INDICES = {
    "NIFTY 50": "^NSEI",
    "SENSEX": "^BSESN",
    "S&P 500": "^GSPC",
    "NASDAQ": "^IXIC",
    "USD/INR": "INR=X",
}


def get_currency_symbol(ticker: str) -> str:
    """Return ₹ for Indian tickers (.NS / .BO / ^NSEI / ^BSESN) else $."""
    t = ticker.upper().strip()
    if t.endswith((".NS", ".BO")) or t in ("^NSEI", "^BSESN"):
        return "₹"
    return "$"


@st.cache_data(ttl=300, show_spinner=False)
def fetch_macro_tape() -> list[dict]:
    """Fetch snapshot metrics for top macro ticker bar."""
    results = []
    for label, symbol in MACRO_INDICES.items():
        try:
            hist = yf.Ticker(symbol).history(period="5d")
            if len(hist) >= 2:
                curr = float(hist["Close"].iloc[-1])
                prev = float(hist["Close"].iloc[-2])
                pct = ((curr - prev) / prev) * 100
                results.append({"label": label, "price": curr, "pct": pct})
        except Exception:
            continue
    return results


@st.cache_data(ttl=300, show_spinner=False)
def fetch_stock_history(ticker: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    """Download OHLCV data and compute technical indicators."""
    df = yf.Ticker(ticker).history(period=period, interval=interval)
    if df.empty:
        return df

    df = df.reset_index()
    date_col = "Datetime" if "Datetime" in df.columns else "Date"
    df.rename(columns={date_col: "Timestamp"}, inplace=True)

    # Moving Averages
    df["SMA_20"] = df["Close"].rolling(window=20).mean()
    df["SMA_50"] = df["Close"].rolling(window=50).mean()
    df["EMA_20"] = df["Close"].ewm(span=20, adjust=False).mean()

    # Bollinger Bands (20, 2)
    std_20 = df["Close"].rolling(window=20).std()
    df["BB_Upper"] = df["SMA_20"] + (2 * std_20)
    df["BB_Lower"] = df["SMA_20"] - (2 * std_20)

    # RSI (14)
    delta = df["Close"].diff()
    gain = delta.clip(lower=0).rolling(window=14).mean()
    loss = (-delta.clip(upper=0)).rolling(window=14).mean()
    rs = gain / loss.replace(0, np.nan)
    df["RSI"] = 100 - (100 / (1 + rs))

    # MACD (12, 26, 9)
    ema_12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema_26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = ema_12 - ema_26
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Hist"] = df["MACD"] - df["MACD_Signal"]

    return df


@st.cache_data(ttl=900, show_spinner=False)
def fetch_stock_fundamentals(ticker: str) -> dict:
    """Fetch company profile, valuation multiples, and news."""
    tk = yf.Ticker(ticker)
    try:
        info = tk.info or {}
    except Exception:
        info = {}

    try:
        news = tk.news[:6] if tk.news else []
    except Exception:
        news = []

    return {"info": info, "news": news}