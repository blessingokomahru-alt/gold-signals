import streamlit as st
import yfinance as yf
import pandas as pd
import ta
from datetime import datetime

st.set_page_config(page_title="Gold Signal AI", page_icon="📈", layout="wide")

st.title("📈 Gold (XAUUSD) Signal Analyzer")
st.caption("Interactive analysis tool — signals only")

@st.cache_data(ttl=60)
def get_data(symbol="GC=F", period="5d", interval="15m"):
    df = yf.download(symbol, period=period, interval=interval, progress=False)
    if df.empty:
        return None
    return df.dropna()

def analyze(df):
    if df is None or len(df) < 50:
        return {"signal": "HOLD", "reason": "Not enough data", "price": 0, "sl": 0, "tp": 0, "rsi": 0}

    close = df["Close"]
    price = float(close.iloc[-1])
    sma_fast = close.rolling(8).mean().iloc[-1]
    sma_slow = close.rolling(21).mean().iloc[-1]
    sma_trend = close.rolling(50).mean().iloc[-1]
    rsi = ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]
    atr = ta.volatility.AverageTrueRange(df["High"], df["Low"], close, window=14).average_true_range().iloc[-1]
    resistance = close.rolling(30).max().iloc[-1]
    support = close.rolling(30).min().iloc[-1]

    signal = "HOLD"
    reasons = []
    if price > resistance and sma_fast > sma_slow > sma_trend and 50 < rsi < 72:
        signal = "BUY"
        reasons.append("Breakout + Uptrend")
    elif price < support and sma_fast < sma_slow < sma_trend and 28 < rsi < 50:
        signal = "SELL"
        reasons.append("Breakdown + Downtrend")

    sl = price - atr * 1.5 if signal == "BUY" else price + atr * 1.5
    tp = price + atr * 2.5 if signal == "BUY" else price - atr * 2.5

    return {
        "signal": signal,
        "reason": " | ".join(reasons) if reasons else "No strong setup",
        "price": round(price, 2),
        "sl": round(sl, 2),
        "tp": round(tp, 2),
        "rsi": round(rsi, 1)
    }

st.sidebar.header("Controls")
if st.sidebar.button("🔄 Refresh"):
    st.rerun()

with st.spinner("Fetching data..."):
    df = get_data()
    result = analyze(df)

col1, col2, col3 = st.columns(3)
col1.metric("Price", f"${result['price']}")
col2.metric("Signal", result["signal"])
col3.metric("RSI", result.get("rsi", "—"))

if result["signal"] == "BUY":
    st.success(f"**BUY** — {result['reason']}")
elif result["signal"] == "SELL":
    st.error(f"**SELL** — {result['reason']}")
else:
    st.info(f"**HOLD** — {result['reason']}")

st.subheader("Suggested Levels")
c1, c2 = st.columns(2)
c1.metric("Stop Loss", f"${result['sl']}")
c2.metric("Take Profit", f"${result['tp']}")

st.caption(f"Updated: {datetime.now().strftime('%H:%M:%S')}")
st.info("Analysis only. Not financial advice.")
