import math
import streamlit as st


# ==========================================
# 1. NORMAL CDF
# ==========================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ==========================================
# 2. BLACK-SCHOLES PRICE
# ==========================================

def black_scholes_price(S, K, T, r, sigma, q, option_type):

    d1 = (
        math.log(S / K) + (r - q + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    if option_type == "Call":

        price = (
            S * math.exp(-q * T) * normal_cdf(d1)
            - K * math.exp(-r * T) * normal_cdf(d2)
        )

    else:

        price = (
            K * math.exp(-r * T) * normal_cdf(-d2)
            - S * math.exp(-q * T) * normal_cdf(-d1)
        )

    return price


# ==========================================
# 3. IMPLIED VOLATILITY USING BISECTION
# ==========================================

def implied_volatility(S, K, T, r, q, market_price, option_type):

    # Initial lower and upper volatility limits

    low = 0.000001
    high = 5.0

    # Check whether the market price can be reproduced
    low_price = black_scholes_price(
        S, K, T, r, low, q, option_type
    )

    high_price = black_scholes_price(
        S, K, T, r, high, q, option_type
    )

    if market_price < low_price or market_price > high_price:
        raise ValueError(
            "Market price is outside the range supported by this model."
        )

    # Repeat the bisection process

    for i in range(200):

        mid = (low + high) / 2

        model_price = black_scholes_price(
            S, K, T, r, mid, q, option_type
        )

        # Check whether the answer is accurate enough

        if abs(model_price - market_price) < 1e-8:
            return mid

        # Adjust the volatility range

        if model_price < market_price:
            low = mid

        else:
            high = mid

    return (low + high) / 2


# ==========================================
# 4. DASHBOARD TITLE
# ==========================================

st.title("Implied Volatility Calculator")

st.write(
    "Calculate implied volatility using the "
    "market price of a European option."
)

st.header("Enter Option Parameters")


# ==========================================
# 5. TAKE INPUTS
# ==========================================

col1, col2 = st.columns(2)

with col1:

    S = st.number_input(
        "Stock Price (S)",
        min_value=0.01,
        value=100.0
    )

    K = st.number_input(
        "Strike Price (K)",
        min_value=0.01,
        value=100.0
    )

    days = st.number_input(
        "Days to Expiry",
        min_value=1,
        value=365
    )

    market_price = st.number_input(
        "Market Option Premium",
        min_value=0.01,
        value=12.0
    )


with col2:

    rate = st.number_input(
        "Risk-free Rate (%)",
        value=5.0
    )

    dividend = st.number_input(
        "Dividend Yield (%)",
        value=0.0
    )

    option_type = st.selectbox(
        "Option Type",
        ["Call", "Put"]
    )


# ==========================================
# 6. CALCULATE IMPLIED VOLATILITY
# ==========================================

if st.button("Calculate Implied Volatility"):

    T = days / 365
    r = rate / 100
    q = dividend / 100

    try:

        iv = implied_volatility(
            S, K, T, r, q, market_price, option_type
        )

        # Calculate theoretical price again using IV

        theoretical_price = black_scholes_price(
            S, K, T, r, iv, q, option_type
        )

        # Display results

        st.success("Implied volatility calculated!")

        st.metric(
            "Implied Volatility",
            f"{iv * 100:.4f}%"
        )

        st.write(
            "Market Premium:",
            round(market_price, 4)
        )

        st.write(
            "Theoretical Price:",
            round(theoretical_price, 4)
        )

        st.write(
            "Difference:",
            f"{abs(market_price - theoretical_price):.8f}"
        )

    except ValueError as error:

        st.error(str(error))