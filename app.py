import streamlit as st

st.set_page_config(
    page_title="Market Chart Learning",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Market Chart Learning")

st.subheader("Educational Chart Analyzer")

st.write(
    "Study candlesticks, market trends "
    "and technical indicators."
)

st.info(
    "Educational mode: no live trading "
    "signals or automatic transactions."
)

st.header("Chart Screenshot")

uploaded_file = st.file_uploader(
    "Upload a chart screenshot",
    type=["png", "jpg", "jpeg"]
)

if uploaded_file:
    st.image(
        uploaded_file,
        caption="Your uploaded chart",
        use_container_width=True
    )

    st.success("Screenshot uploaded successfully!")

st.header("Learning Modules")

st.write("📈 Candlestick patterns")
st.write("📊 RSI indicator")
st.write("📉 MACD indicator")
st.write("〰️ Moving Average")

st.caption("Market Chart Learning - Version 1.0")
