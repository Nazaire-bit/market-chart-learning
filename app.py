

import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="Market Chart Learning",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Market Chart Learning")
st.subheader("Educational Market Analysis Platform")

st.info(
    "Educational mode: this application is designed "
    "to teach chart analysis. It does not execute trades."
)

# SIDEBAR
st.sidebar.title("⚙️ Settings")
st.sidebar.write("Market Chart Learning v2.0")
st.sidebar.caption("Learning and analysis only.")

# SCREENSHOT
st.header("📷 Chart Screenshot")

image = st.file_uploader(
    "Upload a chart screenshot",
    type=["png", "jpg", "jpeg"]
)

if image:
    st.image(
        image,
        caption="Uploaded market chart",
        use_container_width=True
    )

# CSV DATA
st.header("📁 Historical Market Data")

st.write(
    "Upload a CSV file containing Open, High, Low and Close columns."
)

file = st.file_uploader(
    "Upload CSV data",
    type=["csv"]
)

if file:

    try:
        df = pd.read_csv(file)

        df.columns = [
            str(col).strip().capitalize()
            for col in df.columns
        ]

        required = ["Open", "High", "Low", "Close"]

        if not all(col in df.columns for col in required):
            st.error(
                "CSV must contain Open, High, Low and Close columns."
            )

        else:
            for col in required:
                df[col] = pd.to_numeric(
                    df[col], errors="coerce"
                )

            df = df.dropna(subset=required).copy()

            if len(df) < 30:
                st.warning(
                    "Upload at least 30 valid rows for indicator calculations."
                )

            else:
                st.success("Historical data loaded successfully!")

                # MOVING AVERAGES
                df["SMA20"] = df["Close"].rolling(20).mean()
                df["SMA50"] = df["Close"].rolling(50).mean()

                # RSI
                delta = df["Close"].diff()

                gain = delta.clip(lower=0)
                loss = -delta.clip(upper=0)

                avg_gain = gain.ewm(
                    alpha=1/14,
                    adjust=False,
                    min_periods=14
                ).mean()

                avg_loss = loss.ewm(
                    alpha=1/14,
                    adjust=False,
                    min_periods=14
                ).mean()

                rs = avg_gain / avg_loss.replace(0, np.nan)

                df["RSI"] = 100 - (100 / (1 + rs))

                # MACD
                ema12 = df["Close"].ewm(
                    span=12, adjust=False
                ).mean()

                ema26 = df["Close"].ewm(
                    span=26, adjust=False
                ).mean()

                df["MACD"] = ema12 - ema26

                df["Signal"] = df["MACD"].ewm(
                    span=9, adjust=False
                ).mean()

                # RESULTS
                st.header("📊 Technical Indicators")

                last = df.iloc[-1]

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "RSI (14)",
                    f"{last['RSI']:.2f}"
                )

                c2.metric(
                    "MACD",
                    f"{last['MACD']:.4f}"
                )

                c3.metric(
                    "SMA 20",
                    f"{last['SMA20']:.4f}"
                )

                # RSI INTERPRETATION
                st.subheader("RSI Learning")

                if last["RSI"] >= 70:
                    st.warning(
                        "RSI is above 70: traditionally described "
                        "as an overbought zone."
                    )
                elif last["RSI"] <= 30:
                    st.warning(
                        "RSI is below 30: traditionally described "
                        "as an oversold zone."
                    )
                else:
                    st.info(
                        "RSI is between 30 and 70."
                    )

                # MACD INTERPRETATION
                st.subheader("MACD Learning")

                if last["MACD"] > last["Signal"]:
                    st.info(
                        "MACD is above its signal line. "
                        "This is a bullish momentum observation."
                    )
                elif last["MACD"] < last["Signal"]:
                    st.info(
                        "MACD is below its signal line. "
                        "This is a bearish momentum observation."
                    )
                else:
                    st.info("MACD and signal line are equal.")

                # CHART
                st.header("📈 Price and Moving Averages")

                chart = df.set_index(
                    pd.RangeIndex(1, len(df) + 1)
                )

                st.line_chart(
                    chart[["Close", "SMA20", "SMA50"]]
                )

                st.header("🕯️ Candlestick Pattern Learning")

                def detect_pattern(row, previous):
                    body = abs(row["Close"] - row["Open"])
                    candle_range = row["High"] - row["Low"]

                    if candle_range == 0:
                        return "Undefined candle"

                    if body <= candle_range * 0.10:
                        return "Doji: small real body"

                    prev_body = abs(
                        previous["Close"] - previous["Open"]
                    )

                    bullish = row["Close"] > row["Open"]
                    bearish = row["Close"] < row["Open"]

                    prev_bullish = (
                        previous["Close"] > previous["Open"]
                    )

                    prev_bearish = (
                        previous["Close"] < previous["Open"]
                    )

                    if (
                        bullish and prev_bearish
                        and row["Open"] <= previous["Close"]
                        and row["Close"] >= previous["Open"]
                        and body > prev_body
                    ):
                        return "Bullish Engulfing"

                    if (
                        bearish and prev_bullish
                        and row["Open"] >= previous["Close"]
                        and row["Close"] <= previous["Open"]
                        and body > prev_body
                    ):
                        return "Bearish Engulfing"

                    return "Other candle pattern"

                latest_pattern = detect_pattern(
                    df.iloc[-1],
                    df.iloc[-2]
                )

                st.write(
                    f"Latest candle observation: **{latest_pattern}**"
                )

                st.caption(
                    "Patterns are educational descriptions, "
                    "not predictions of future prices."
                )

                st.header("📋 Latest Market Data")

                st.dataframe(
                    df.tail(10),
                    use_container_width=True
                )

    except Exception as error:
        st.error(f"Unable to read this file: {error}")

else:
    st.info(
        "Upload a CSV file to calculate RSI, MACD "
        "and Moving Averages."
    )

# LEARNING MODULES
st.header("📚 Learning Modules")

with st.expander("Candlestick Patterns"):
    st.write(
        "Learn Doji, Bullish Engulfing and Bearish Engulfing."
    )

with st.expander("RSI Indicator"):
    st.write(
        "RSI measures the speed and magnitude of recent price changes."
    )

with st.expander("MACD Indicator"):
    st.write(
        "MACD compares two exponential moving averages."
    )

with st.expander("Moving Average"):
    st.write(
        "Moving averages help students study historical price trends."
    )

st.divider()

st.caption(
    "Market Chart Learning v2.0 | Educational purposes only."
)
