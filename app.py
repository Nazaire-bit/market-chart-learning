
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Market Chart Learning",
    page_icon="📊",
    layout="wide"
)

# ================= DESIGN =================

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at top, #17264A, #080D1B 65%);
    color: #EAF2FF;
}
[data-testid="stSidebar"] {
    background: #0C1428;
    border-right: 1px solid #244A83;
}
h1, h2, h3 {
    color: #63BDFF !important;
}
p, label {
    color: #DCE8FF;
}
div.stButton > button {
    background: linear-gradient(100deg, #176BFF, #753BFF);
    color: white;
    border: 1px solid #4B8DFF;
    border-radius: 12px;
    padding: 12px;
    font-weight: bold;
}
[data-testid="stMetric"] {
    background: #111D38;
    border: 1px solid #28528D;
    padding: 15px;
    border-radius: 12px;
}
div[data-testid="stFileUploader"] {
    background: #111B32;
    border: 1px dashed #397BCB;
    border-radius: 12px;
    padding: 10px;
}
hr {
    border-color: #29446D;
}
</style>
""", unsafe_allow_html=True)

# ================= HEADER =================

st.markdown("""
<div style="text-align:center; padding:18px 5px;">
    <h1 style="font-size:36px; letter-spacing:2px;">
        📊 MARKET CHART LEARNING
    </h1>
    <p style="color:#9CB8E8;">
        FUTURISTIC MARKET ANALYSIS PLATFORM
    </p>
    <p style="color:#65BFFF;">
        LEARN • ANALYZE • UNDERSTAND
    </p>
</div>
""", unsafe_allow_html=True)

st.info(
    "Educational platform only. No trading execution, "
    "CALL/PUT signals or profit predictions."
)

# ================= SETTINGS =================

st.sidebar.markdown("## ⚙️ ANALYSIS SETTINGS")

pairs = [
    "EUR/USD",
    "GBP/USD",
    "USD/JPY",
    "AUD/USD",
    "USD/CAD",
    "EUR/GBP",
    "NZD/USD",
    "USD/CHF",
    "EUR/USD OTC (demo)",
    "GBP/USD OTC (demo)",
    "USD/JPY OTC (demo)",
    "AUD/USD OTC (demo)"
]

pair = st.sidebar.selectbox(
    "Currency Pair",
    pairs
)

time_options = [
    "3S",
    "5S",
    "15S",
    "30S"
]

candle_timeframe = st.sidebar.selectbox(
    "Candlestick Analysis Interval",
    time_options
)

comparison_timeframe = st.sidebar.selectbox(
    "Comparison Analysis Interval",
    time_options,
    index=2
)

st.sidebar.markdown("---")
st.sidebar.caption("MARKET CHART LEARNING")
st.sidebar.caption("Version 3.0")

# ================= MAIN INTERFACE =================

st.markdown("## 📡 MARKET WORKSPACE")

c1, c2 = st.columns(2)

with c1:
    st.markdown("### 🕯️ Chart Interval")
    st.markdown(
        f"<h2 style='color:#65BDFF'>{candle_timeframe}</h2>",
        unsafe_allow_html=True
    )

with c2:
    st.markdown("### 🔎 Comparison Interval")
    st.markdown(
        f"<h2 style='color:#A78BFA'>{comparison_timeframe}</h2>",
        unsafe_allow_html=True
    )

st.caption(
    "These settings describe analysis intervals only. "
    "They do not set transaction durations."
)

st.markdown("---")

# ================= UPLOAD =================

left, right = st.columns(2)

with left:
    st.markdown("### 📷 CHART SCREENSHOT")

    screenshot = st.file_uploader(
        "Upload or take a chart photo",
        type=["png", "jpg", "jpeg"],
        key="chart_image"
    )

    if screenshot:
        st.image(
            screenshot,
            caption="Uploaded chart",
            use_container_width=True
        )
        st.warning(
            "Screenshot display is available. "
            "Automatic image recognition is not yet implemented."
        )

with right:
    st.markdown("### 📁 HISTORICAL DATA")

    csv_file = st.file_uploader(
        "Upload CSV market data",
        type=["csv"],
        key="market_csv"
    )

    st.markdown("""
    Required columns:
    - Open
    - High
    - Low
    - Close
    """)

st.markdown("---")

# ================= FUNCTIONS =================

def calculate_rsi(series, period=14):
    delta = series.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    avg_loss = loss.ewm(
        alpha=1 / period,
        adjust=False,
        min_periods=period
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain > 0), 100
    )

    rsi = rsi.mask(
        (avg_gain == 0) & (avg_loss > 0), 0
    )

    rsi = rsi.mask(
        (avg_gain == 0) & (avg_loss == 0), 50
    )

    return rsi


def detect_pattern(data):
    if len(data) < 2:
        return "Insufficient candle data"

    previous = data.iloc[-2]
    current = data.iloc[-1]

    body = abs(
        current["Close"] - current["Open"]
    )

    candle_range = (
        current["High"] - current["Low"]
    )

    if candle_range > 0 and body <= candle_range * 0.1:
        return "Doji"

    prev_bearish = (
        previous["Close"] < previous["Open"]
    )

    prev_bullish = (
        previous["Close"] > previous["Open"]
    )

    curr_bullish = (
        current["Close"] > current["Open"]
    )

    curr_bearish = (
        current["Close"] < current["Open"]
    )

    if (
        prev_bearish
        and curr_bullish
        and current["Open"] <= previous["Close"]
        and current["Close"] >= previous["Open"]
    ):
        return "Bullish Engulfing"

    if (
        prev_bullish
        and curr_bearish
        and current["Open"] >= previous["Close"]
        and current["Close"] <= previous["Open"]
    ):
        return "Bearish Engulfing"

    return "Other / No recognized pattern"


# ================= ANALYSIS =================

st.markdown("## 🧠 EDUCATIONAL ANALYSIS")

analyze = st.button(
    "🚀 ANALYZE MARKET DATA",
    use_container_width=True
)

if analyze:

    if csv_file is None:
        st.error(
            "Upload a CSV file before starting the analysis."
        )

    else:
        try:
            data = pd.read_csv(csv_file)

            data.columns = [
                str(col).strip().lower()
                for col in data.columns
            ]

            required = [
                "open",
                "high",
                "low",
                "close"
            ]

            if not all(
                col in data.columns for col in required
            ):
                st.error(
                    "Missing columns. Required: "
                    "Open, High, Low, Close."
                )

            else:
                for col in required:
                    data[col] = pd.to_numeric(
                        data[col],
                        errors="coerce"
                    )

                data = data.dropna(
                    subset=required
                ).reset_index(drop=True)

                data = data.rename(columns={
                    "open": "Open",
                    "high": "High",
                    "low": "Low",
                    "close": "Close"
                })

                if len(data) < 2:
                    st.error(
                        "Not enough valid historical data."
                    )

                else:
                    # Indicators
                    data["SMA20"] = (
                        data["Close"].rolling(20).mean()
                    )

                    data["SMA50"] = (
                        data["Close"].rolling(50).mean()
                    )

                    data["RSI"] = calculate_rsi(
                        data["Close"]
                    )

                    ema12 = data["Close"].ewm(
                        span=12,
                        adjust=False
                    ).mean()

                    ema26 = data["Close"].ewm(
                        span=26,
                        adjust=False
                    ).mean()

                    data["MACD"] = ema12 - ema26

                    data["Signal"] = data["MACD"].ewm(
                        span=9,
                        adjust=False
                    ).mean()

                    latest = data.iloc[-1]

                    st.success(
                        "Historical data loaded successfully!"
                    )

                    # Market bias
                    if (
                        pd.notna(latest["SMA20"])
                        and pd.notna(latest["SMA50"])
                    ):

                        if (
                            latest["SMA20"] > latest["SMA50"]
                            and latest["MACD"] > latest["Signal"]
                        ):
                            bias = "BULLISH"
                            explanation = (
                                "SMA20 is above SMA50 and MACD "
                                "is above its signal line. "
                                "These observations suggest positive momentum."
                            )

                        elif (
                            latest["SMA20"] < latest["SMA50"]
                            and latest["MACD"] < latest["Signal"]
                        ):
                            bias = "BEARISH"
                            explanation = (
                                "SMA20 is below SMA50 and MACD "
                                "is below its signal line. "
                                "These observations suggest negative momentum."
                            )

                        else:
                            bias = "NEUTRAL / MIXED"
                            explanation = (
                                "The indicators do not show "
                                "a consistent direction."
                            )

                    else:
                        bias = "INSUFFICIENT DATA"
                        explanation = (
                            "At least 50 candles are needed "
                            "for the SMA20/SMA50 comparison."
                        )

                    st.markdown("---")
                    st.markdown("### 📊 MARKET OBSERVATION")

                    st.markdown(
                        f"""
                        <div style="
                            background:linear-gradient(
                                120deg,#111D38,#20204A
                            );
                            border:1px solid #438BEA;
                            border-radius:16px;
                            padding:24px;
                            text-align:center;">
                            <h1 style="color:#65BDFF;">
                                {bias}
                            </h1>
                            <p>{explanation}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    st.caption(
                        "This is an educational observation, "
                        "not a trading signal or profit probability."
                    )

                    # Metrics
                    st.markdown("---")
                    st.markdown("### 📈 TECHNICAL INDICATORS")

                    a, b, c = st.columns(3)

                    rsi = latest["RSI"]
                    macd = latest["MACD"]
                    sma = latest["SMA20"]

                    a.metric(
                        "RSI (14)",
                        f"{rsi:.2f}"
                        if pd.notna(rsi) else "N/A"
                    )

                    b.metric(
                        "MACD",
                        f"{macd:.4f}"
                        if pd.notna(macd) else "N/A"
                    )

                    c.metric(
                        "SMA 20",
                        f"{sma:.4f}"
                        if pd.notna(sma) else "N/A"
                    )

                    # Pattern
                    st.markdown("---")
                    st.markdown("### 🕯️ CANDLESTICK PATTERN")

                    pattern = detect_pattern(data)

                    st.info(
                        f"Observed pattern: {pattern}"
                    )

                    # Learning
                    st.markdown("---")
                    st.markdown("### 📚 LEARNING NOTES")

                    if pd.notna(rsi):

                        if rsi > 70:
                            st.warning(
                                "RSI above 70: traditionally "
                                "known as the overbought zone."
                            )

                        elif rsi < 30:
                            st.warning(
                                "RSI below 30: traditionally "
                                "known as the oversold zone."
                            )

                        else:
                            st.info(
                                "RSI is between 30 and 70."
                            )

                    if latest["MACD"] > latest["Signal"]:
                        st.info(
                            "MACD is above its signal line."
                        )

                    elif latest["MACD"] < latest["Signal"]:
                        st.info(
                            "MACD is below its signal line."
                        )

                    # Chart
                    st.markdown("---")
                    st.markdown("### 📉 PRICE & MOVING AVERAGES")

                    chart = data[
                        ["Close", "SMA20", "SMA50"]
                    ].tail(100)

                    st.line_chart(chart)

                    # Table
                    st.markdown("---")
                    st.markdown("### 📋 LATEST MARKET DATA")

                    st.dataframe(
                        data.tail(10),
                        use_container_width=True
                    )

                    with st.expander(
                        "📖 Learn about the indicators"
                    ):
                        st.markdown("""
                        **RSI:** Measures recent price momentum.

                        **MACD:** Compares moving averages
                        to study momentum.

                        **SMA20:** Average closing price
                        over 20 candles.

                        **SMA50:** Average closing price
                        over 50 candles.

                        **Doji:** A candle with a small body.

                        **Bullish Engulfing:** A two-candle
                        pattern where the second candle's
                        body covers the previous candle's body.

                        **Bearish Engulfing:** The opposite
                        of a bullish engulfing pattern.
                        """)

        except Exception as error:
            st.error(
                f"Unable to process the file: {error}"
            )

# ================= FOOTER =================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:18px;">
    <h3>MARKET CHART LEARNING</h3>
    <p style="color:#8CA7D5;">
        Educational Market Analysis Platform
    </p>
    <p style="font-size:12px;color:#7185A8;">
        Learn the market. Understand the data.
    </p>
</div>
""", unsafe_allow_html=True)
