from datetime import datetime, timezone
import streamlit as st
import pandas as pd

from src.data_loader import (
    WATCHLISTS,
    get_currency_symbol,
    fetch_macro_tape,
    fetch_stock_history,
    fetch_stock_fundamentals,
)
from src.charts import build_terminal_chart

st.set_page_config(
    page_title="EQUITY TERMINAL // IN + US",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_css(filepath: str) -> None:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass


def format_large_number(num, currency: str = "") -> str:
    if num is None or pd.isna(num):
        return "N/A"
    num = float(num)
    if abs(num) >= 1e12:
        return f"{currency}{num / 1e12:.2f}T"
    if abs(num) >= 1e9:
        return f"{currency}{num / 1e9:.2f}B"
    if abs(num) >= 1e7 and currency == "₹":
        return f"{currency}{num / 1e7:.2f}Cr"
    if abs(num) >= 1e6:
        return f"{currency}{num / 1e6:.2f}M"
    return f"{currency}{num:,.2f}"


load_css("assets/style.css")

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.markdown("### ⚡ TERMINAL CONTROLS")
    market_region = st.radio("MARKET EXCHANGE", list(WATCHLISTS.keys()), horizontal=False)

    preset_name = st.selectbox("WATCHLIST TICKER", list(WATCHLISTS[market_region].keys()))
    default_symbol = WATCHLISTS[market_region][preset_name]

    custom_ticker = st.text_input(
        "OR CUSTOM SYMBOL",
        placeholder="e.g., ZOMATO.NS, WIPRO.NS, AMD, PLTR",
        help="Append .NS for NSE India or .BO for BSE India. Leave blank to use Watchlist.",
    ).strip().upper()

    active_ticker = custom_ticker if custom_ticker else default_symbol

    st.divider()
    st.markdown("### 🕒 TIMEFRAME & OVERLAYS")
    period_map = {
        "1 Month (1D)": ("1mo", "1d"),
        "3 Months (1D)": ("3mo", "1d"),
        "6 Months (1D)": ("6mo", "1d"),
        "1 Year (1D)": ("1y", "1d"),
        "5 Years (1W)": ("5y", "1wk"),
    }
    tf_label = st.selectbox("RANGE / INTERVAL", list(period_map.keys()), index=2)
    period, interval = period_map[tf_label]

    show_sma = st.checkbox("SMA 20 & SMA 50", value=True)
    show_bb = st.checkbox("Bollinger Bands (20, 2)", value=False)
    sub_indicator = st.radio("LOWER PANE OSCILLATOR", ["RSI", "MACD"], horizontal=True)

    st.divider()
    if st.button("🔄 FORCE REFRESH DATA", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

# --- TOP TERMINAL HEADER ---
utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
st.markdown(
    f"""
    <div class="terminal-header">
        <div class="terminal-title">█ EQUITY INTELLIGENCE TERMINAL // IN + US</div>
        <div class="terminal-badge">LIVE FEED • {utc_now}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- MACRO TICKER TAPE ---
macro_data = fetch_macro_tape()
if macro_data:
    m_cols = st.columns(len(macro_data))
    for col, item in zip(m_cols, macro_data):
        col.metric(
            label=item["label"],
            value=f"{item['price']:,.2f}",
            delta=f"{item['pct']:+.2f}%",
        )

st.markdown("")

# --- LOAD EQUITY DATA ---
with st.spinner(f"Fetching terminal telemetry for {active_ticker}..."):
    df = fetch_stock_history(active_ticker, period=period, interval=interval)
    fundamentals = fetch_stock_fundamentals(active_ticker)

if df.empty:
    st.error(
        f"No market data returned for **{active_ticker}**. "
        "Verify ticker symbol (use `.NS` for NSE India, e.g., `INFY.NS`)."
    )
    st.stop()

info = fundamentals["info"]
news_items = fundamentals["news"]
currency = get_currency_symbol(active_ticker)

company_name = info.get("longName") or info.get("shortName") or active_ticker
sector = info.get("sector", "Index / Equity")
exchange = info.get("exchange", market_region)

st.subheader(f"{company_name} (`{active_ticker}`) • {exchange} | {sector}")

# --- KEY KPI ROW ---
latest_close = float(df["Close"].iloc[-1])
prev_close = float(df["Close"].iloc[-2]) if len(df) > 1 else latest_close
price_change = latest_close - prev_close
pct_change = (price_change / prev_close) * 100 if prev_close else 0.0

day_high = float(df["High"].iloc[-1])
day_low = float(df["Low"].iloc[-1])
latest_vol = int(df["Volume"].iloc[-1])
latest_rsi = float(df["RSI"].iloc[-1]) if not pd.isna(df["RSI"].iloc[-1]) else 0.0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("LAST PRICE", f"{currency}{latest_close:,.2f}", f"{price_change:+.2f} ({pct_change:+.2f}%)")
k2.metric("SESSION RANGE", f"{currency}{day_low:,.2f} - {day_high:,.2f}")
k3.metric("MARKET CAP", format_large_number(info.get("marketCap"), currency))
k4.metric("TRAILING P/E", f"{info.get('trailingPE'):.2f}" if info.get("trailingPE") else "N/A")
k5.metric("RSI (14)", f"{latest_rsi:.1f}", "Overbought" if latest_rsi > 70 else ("Oversold" if latest_rsi < 30 else "Neutral"))

# --- MAIN WORKSPACE TABS ---
tab_chart, tab_fundamentals, tab_news, tab_data = st.tabs(
    ["📊 TECHNICAL CHART", "🏛️ FUNDAMENTALS", "📰 NEWS WIRE", "🔢 RAW OHLCV"]
)

with tab_chart:
    fig = build_terminal_chart(
        df=df,
        ticker=active_ticker,
        currency=currency,
        show_sma=show_sma,
        show_bb=show_bb,
        sub_indicator=sub_indicator,
    )
    st.plotly_chart(fig, use_container_width=True)

with tab_fundamentals:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### VALUATION & TRADING METRICS")
        val_table = {
            "Metric": [
                "52-Week High",
                "52-Week Low",
                "Forward P/E",
                "Price to Book (P/B)",
                "Dividend Yield",
                "Beta (5Y Monthly)",
                "Latest Volume",
            ],
            "Value": [
                f"{currency}{info.get('fiftyTwoWeekHigh', 0):,.2f}" if info.get("fiftyTwoWeekHigh") else "N/A",
                f"{currency}{info.get('fiftyTwoWeekLow', 0):,.2f}" if info.get("fiftyTwoWeekLow") else "N/A",
                f"{info.get('forwardPE'):.2f}" if info.get("forwardPE") else "N/A",
                f"{info.get('priceToBook'):.2f}" if info.get("priceToBook") else "N/A",
                f"{info.get('dividendYield') * 100:.2f}%" if info.get("dividendYield") else "N/A",
                f"{info.get('beta'):.2f}" if info.get("beta") else "N/A",
                f"{latest_vol:,}",
            ],
        }
        st.dataframe(pd.DataFrame(val_table), use_container_width=True, hide_index=True)

    with c2:
        st.markdown("#### FINANCIAL HEALTH & MARGINS")
        fin_table = {
            "Metric": [
                "Total Revenue",
                "EBITDA",
                "Profit Margin",
                "Operating Margin",
                "Return on Equity (ROE)",
                "Debt to Equity",
                "Free Cash Flow",
            ],
            "Value": [
                format_large_number(info.get("totalRevenue"), currency),
                format_large_number(info.get("ebitda"), currency),
                f"{info.get('profitMargins') * 100:.2f}%" if info.get("profitMargins") else "N/A",
                f"{info.get('operatingMargins') * 100:.2f}%" if info.get("operatingMargins") else "N/A",
                f"{info.get('returnOnEquity') * 100:.2f}%" if info.get("returnOnEquity") else "N/A",
                f"{info.get('debtToEquity'):.2f}" if info.get("debtToEquity") else "N/A",
                format_large_number(info.get("freeCashflow"), currency),
            ],
        }
        st.dataframe(pd.DataFrame(fin_table), use_container_width=True, hide_index=True)

    if info.get("longBusinessSummary"):
        st.markdown("#### BUSINESS SUMMARY")
        st.info(info["longBusinessSummary"])

with tab_news:
    if not news_items:
        st.info("No recent headlines available via Yahoo Finance for this ticker.")
    else:
        for item in news_items:
            content = item.get("content", item)
            title = content.get("title", "Untitled Headline")
            provider = content.get("provider", {}).get("displayName", "Market Wire")
            link = (
                content.get("canonicalUrl", {}).get("url")
                or content.get("clickThroughUrl", {}).get("url")
                or "#"
            )
            st.markdown(f"**[{title}]({link})** — *{provider}*")
            st.divider()

with tab_data:
    display_df = df.sort_values("Timestamp", ascending=False).copy()
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    csv_bytes = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ EXPORT OHLCV + INDICATORS (CSV)",
        data=csv_bytes,
        file_name=f"{active_ticker}_terminal_data.csv",
        mime="text/csv",
    )