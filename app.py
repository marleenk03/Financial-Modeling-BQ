"""Extended Sin Stocks: Streamlit app (starter version).

The full backtest, consistent with the group's notebook, will replace this page.
"""
import streamlit as st

st.set_page_config(page_title="Extended Sin Stocks", page_icon="📈", layout="wide")

st.title("Extended Sin Stocks")
st.subheader(
    "An equal-weight portfolio of US tobacco, alcohol, gambling and defence stocks"
)

cols = st.columns(4)
for col, (industry, n) in zip(
    cols, [("Tobacco", 4), ("Alcohol", 5), ("Gambling", 10), ("Defence", 6)]
):
    col.metric(industry, "25%", f"{n} stocks", delta_color="off")

st.info(
    "This app is under construction. The interactive backtest against the "
    "S&P 500 will appear here soon."
)

st.caption(
    "2270 Financial Modeling · Nova School of Business and Economics · Moodle group BQ"
)
