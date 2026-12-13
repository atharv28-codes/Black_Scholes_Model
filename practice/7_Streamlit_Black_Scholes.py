import math
import streamlit as st


# ==========================================
# 1. BLACK-SCHOLES CALCULATION
# ==========================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def black_scholes(S, K, T, r, sigma, q, option_type):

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
# 2. DASHBOARD TITLE
# ==========================================

st.title("Black-Scholes Options Calculator")

st.write("Calculate European Call and Put option prices.")

st.header("Enter Option Parameters")


# ==========================================
# 3. TAKE INPUTS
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


# ==========================================
# 4. SELECT CALL OR PUT
# ==========================================

option_type = st.selectbox(
    "Select Option Type",
    ["Call", "Put"]
)


# ==========================================
# 5. CALCULATE OPTION PRICE
# ==========================================

if st.button("Calculate Option Price"):

    # Convert inputs into correct units

    T = days / 365
    r = rate / 100
    sigma = volatility / 100
    q = dividend / 100

    # Calculate theoretical option price

    price = black_scholes(
        S, K, T, r, sigma, q, option_type
    )

    # Display result

    st.success("Calculation completed!")

    st.metric(
        label=f"European {option_type} Price",
        value=f"{price:.4f}"
    )

    st.caption("Price calculated using the Black-Scholes model.")