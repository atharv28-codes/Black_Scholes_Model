import streamlit as st


# 1. TITLE AND TEXT

st.title("Black-Scholes Options Dashboard")

st.write("Welcome! This is our first Streamlit application.")

st.header("Enter Option Details")


# 2. CREATE TWO COLUMNS

col1, col2 = st.columns(2)


# 3. TAKE INPUTS

with col1:
    stock_price = st.number_input(
        "Current Stock Price (S)",
        min_value=0.01,
        value=100.0
    )

    strike_price = st.number_input(
        "Strike Price (K)",
        min_value=0.01,
        value=100.0
    )


with col2:
    days = st.number_input(
        "Days to Expiry",
        min_value=1,
        value=365
    )

    volatility = st.slider(
        "Volatility (%)",
        min_value=1,
        max_value=100,
        value=20
    )


# 4. DROPDOWN MENU

option_type = st.selectbox(
    "Select Option Type",
    ["Call", "Put"]
)


# 5. BUTTON

if st.button("Show My Inputs"):

    st.success("Your inputs have been received!")

    st.write("Option Type:", option_type)
    st.write("Stock Price:", stock_price)
    st.write("Strike Price:", strike_price)
    st.write("Days to Expiry:", days)
    st.write("Volatility:", volatility, "%")


# 6. DISPLAY A TABLE

st.header("Input Summary")

data = [
    {"Parameter": "Stock Price", "Value": stock_price},
    {"Parameter": "Strike Price", "Value": strike_price},
    {"Parameter": "Days to Expiry", "Value": days},
    {"Parameter": "Volatility", "Value": f"{volatility}%"},
    {"Parameter": "Option Type", "Value": option_type}
]

st.table(data)


# 7. DISPLAY A GRAPH

st.header("Sample Graph")

st.caption("Illustrative values only, not actual option prices.")

chart_data = {
    "Stock Price": [80, 90, 100, 110, 120],
    "Illustrative Call Value": [2, 4, 7, 11, 16]
}

st.line_chart(chart_data)