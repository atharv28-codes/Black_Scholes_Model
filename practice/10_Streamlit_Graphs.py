import math
import streamlit as st


# ==========================================
# 1. MATHEMATICAL FUNCTIONS
# ==========================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ==========================================
# 2. BLACK-SCHOLES PRICING FUNCTION
# ==========================================

def black_scholes_prices(S, K, T, r, sigma, q):

    d1 = (
        math.log(S / K) + (r - q + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    call = (
        S * math.exp(-q * T) * normal_cdf(d1)
        - K * math.exp(-r * T) * normal_cdf(d2)
    )

    put = (
        K * math.exp(-r * T) * normal_cdf(-d2)
        - S * math.exp(-q * T) * normal_cdf(-d1)
    )

    return call, put


# ==========================================
# 3. DASHBOARD TITLE
# ==========================================

st.title("Black-Scholes Interactive Graphs")

st.write("Explore how different parameters affect option prices.")


# ==========================================
# 4. TAKE INPUTS
# ==========================================

st.header("Enter Base Parameters")

col1, col2 = st.columns(2)

with col1:

    S = st.number_input(
        "Stock Price",
        min_value=0.01,
        value=100.0
    )

    K = st.number_input(
        "Strike Price",
        min_value=0.01,
        value=100.0
    )

    days = st.number_input(
        "Days to Expiry",
        min_value=1,
        value=365
    )


with col2:

    rate = st.number_input(
        "Risk-free Rate (%)",
        value=5.0
    )

    volatility = st.number_input(
        "Volatility (%)",
        min_value=0.1,
        value=20.0
    )

    dividend = st.number_input(
        "Dividend Yield (%)",
        value=0.0
    )


# Convert percentages and days

T = days / 365
r = rate / 100
sigma = volatility / 100
q = dividend / 100


# ==========================================
# 5. DISPLAY CURRENT OPTION PRICES
# ==========================================

call, put = black_scholes_prices(S, K, T, r, sigma, q)

st.header("Current Option Prices")

col1, col2 = st.columns(2)

with col1:
    st.metric("European Call Price", f"{call:.4f}")

with col2:
    st.metric("European Put Price", f"{put:.4f}")


# ==========================================
# 6. GRAPH 1: PRICE VS STOCK PRICE
# ==========================================

st.header("1. Option Price vs Stock Price")

stock_prices = []
call_prices = []
put_prices = []

for i in range(50):

    stock = S * (0.5 + i / 49)

    call, put = black_scholes_prices(
        stock, K, T, r, sigma, q
    )

    stock_prices.append(stock)
    call_prices.append(call)
    put_prices.append(put)


chart_data = {
    "Stock Price": stock_prices,
    "Call Price": call_prices,
    "Put Price": put_prices
}

st.line_chart(
    chart_data,
    x="Stock Price",
    y=["Call Price", "Put Price"],
    x_label="Stock Price",
    y_label="Option Price"
)


# ==========================================
# 7. GRAPH 2: PRICE VS VOLATILITY
# ==========================================

st.header("2. Option Price vs Volatility")

volatility_values = []
call_prices = []
put_prices = []

for i in range(50):

    vol = 5 + i * (80 - 5) / 49

    sigma_value = vol / 100

    call, put = black_scholes_prices(
        S, K, T, r, sigma_value, q
    )

    volatility_values.append(vol)
    call_prices.append(call)
    put_prices.append(put)


chart_data = {
    "Volatility (%)": volatility_values,
    "Call Price": call_prices,
    "Put Price": put_prices
}

st.line_chart(
    chart_data,
    x="Volatility (%)",
    y=["Call Price", "Put Price"],
    x_label="Volatility (%)",
    y_label="Option Price"
)


# ==========================================
# 8. GRAPH 3: PRICE VS TIME TO EXPIRY
# ==========================================

st.header("3. Option Price vs Time to Expiry")

time_values = []
call_prices = []
put_prices = []

max_days = max(365, 2 * days)

for i in range(50):

    time_days = 1 + i * (max_days - 1) / 49

    time_years = time_days / 365

    call, put = black_scholes_prices(
        S, K, time_years, r, sigma, q
    )

    time_values.append(time_days)
    call_prices.append(call)
    put_prices.append(put)


chart_data = {
    "Days to Expiry": time_values,
    "Call Price": call_prices,
    "Put Price": put_prices
}

st.line_chart(
    chart_data,
    x="Days to Expiry",
    y=["Call Price", "Put Price"],
    x_label="Days to Expiry",
    y_label="Option Price"
)


st.success("All three graphs generated successfully!")