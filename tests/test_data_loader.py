from src.data_loader import get_currency_symbol, fetch_stock_history


def test_currency_detection():
    assert get_currency_symbol("RELIANCE.NS") == "₹"
    assert get_currency_symbol("TCS.BO") == "₹"
    assert get_currency_symbol("^NSEI") == "₹"
    assert get_currency_symbol("AAPL") == "$"
    assert get_currency_symbol("NVDA") == "$"


def test_fetch_indian_equity():
    df = fetch_stock_history("TCS.NS", period="1mo", interval="1d")
    assert not df.empty
    assert {"Close", "SMA_20", "RSI", "MACD"}.issubset(df.columns)


def test_fetch_us_equity():
    df = fetch_stock_history("MSFT", period="1mo", interval="1d")
    assert not df.empty
    assert len(df) > 10