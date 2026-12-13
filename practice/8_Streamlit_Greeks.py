import math
import streamlit as st


# ==========================================
# 1. MATHEMATICAL FUNCTIONS
# ==========================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def normal_pdf(x):
    return math.exp(-0.5 * x**2) / math.sqrt(2 * math.pi)


# ==========================================
# 2. BLACK-SCHOLES OPTION PRICES
# ==========================================

def black_scholes(S, K, T, r, sigma, q):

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
# 3. CALCULATE THE GREEKS
# ==========================================

def calculate_greeks(S, K, T, r, sigma, q):

    d1 = (
        math.log(S / K) + (r - q + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    pdf = normal_pdf(d1)

    # DELTA

    call_delta = math.exp(-q * T) * normal_cdf(d1)
    put_delta = math.exp(-q * T) * (normal_cdf(d1) - 1)

    # GAMMA

    gamma = (
        math.exp(-q * T) * pdf
        / (S * sigma * math.sqrt(T))
    )

    # THETA

    common = (
        -S * math.exp(-q * T) * pdf * sigma
        / (2 * math.sqrt(T))
    )

    call_theta = (
        common
        - r * K * math.exp(-r * T) * normal_cdf(d2)
        + q * S * math.exp(-q * T) * normal_cdf(d1)
    ) / 365

    put_theta = (
        common
        + r * K * math.exp(-r * T) * normal_cdf(-d2)
        - q * S * math.exp(-q * T) * normal_cdf(-d1)
    ) / 365

    # VEGA (per 1% change in volatility)

    vega = (
        S * math.exp(-q * T) * pdf * math.sqrt(T)
    ) / 100

    # RHO (per 1 percentage-point change in rate)

    call_rho = (
        K * T * math.exp(-r * T) * normal_cdf(d2)
    ) / 100

    put_rho = (
        -K * T * math.exp(-r * T) * normal_cdf(-d2)
    ) / 100

    return (
        call_delta, put_delta,
        gamma,
        call_theta, put_theta,
        vega,
        call_rho, put_rho
    )


# ==========================================
# 4. DASHBOARD TITLE
# ==========================================

st.title("Black-Scholes Greeks Dashboard")

st.write("Calculate option prices and their sensitivities.")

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
# 6. CALCULATE AND DISPLAY RESULTS
# ==========================================

if st.button("Calculate Prices and Greeks"):

    # Convert inputs

    T = days / 365
    r = rate / 100
    sigma = volatility / 100
    q = dividend / 100

    # Calculate option prices

    call, put = black_scholes(S, K, T, r, sigma, q)

    # Calculate Greeks

    (
        call_delta, put_delta,
        gamma,
        call_theta, put_theta,
        vega,
        call_rho, put_rho
    ) = calculate_greeks(S, K, T, r, sigma, q)

    # Display option prices

    st.header("Option Prices")

    col1, col2 = st.columns(2)

    with col1:
        st.metric("European Call Price", f"{call:.4f}")

    with col2:
        st.metric("European Put Price", f"{put:.4f}")

    # Create Greeks table

    st.header("Option Greeks")

    greeks_data = [

        {
            "Greek": "Delta",
            "Call": f"{call_delta:.4f}",
            "Put": f"{put_delta:.4f}",
            "Meaning": "Sensitivity to stock price"
        },

        {
            "Greek": "Gamma",
            "Call": f"{gamma:.4f}",
            "Put": f"{gamma:.4f}",
            "Meaning": "Change in Delta"
        },

        {
            "Greek": "Theta (daily)",
            "Call": f"{call_theta:.4f}",
            "Put": f"{put_theta:.4f}",
            "Meaning": "Daily time decay"
        },

        {
            "Greek": "Vega (per 1%)",
            "Call": f"{vega:.4f}",
            "Put": f"{vega:.4f}",
            "Meaning": "Sensitivity to volatility"
        },

        {
            "Greek": "Rho (per 1%)",
            "Call": f"{call_rho:.4f}",
            "Put": f"{put_rho:.4f}",
            "Meaning": "Sensitivity to interest rate"
        }
    ]

    st.table(greeks_data)

    st.caption(
        "Theta is per day. Vega and Rho are per "
        "1 percentage-point change."
    )