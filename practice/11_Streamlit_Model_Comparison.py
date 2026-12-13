import math
import time
import numpy as np
import streamlit as st


# ==========================================
# 1. BLACK-SCHOLES MODEL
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
# 2. BINOMIAL TREE
# ==========================================

def binomial_price(S, K, T, r, sigma, q, steps, option_type, american=False):

    dt = T / steps

    u = math.exp(sigma * math.sqrt(dt))
    d = 1 / u

    p = (math.exp((r - q) * dt) - d) / (u - d)

    if p < 0 or p > 1:
        raise ValueError(
            "Invalid Binomial probability. Try increasing the steps."
        )

    discount = math.exp(-r * dt)

    # Payoffs at expiry

    option_values = []

    for up_moves in range(steps + 1):

        down_moves = steps - up_moves

        final_stock = S * (u ** up_moves) * (d ** down_moves)

        if option_type == "Call":
            payoff = max(final_stock - K, 0)
        else:
            payoff = max(K - final_stock, 0)

        option_values.append(payoff)

    # Work backwards through the tree

    for step in range(steps - 1, -1, -1):

        new_values = []

        for up_moves in range(step + 1):

            continuation = discount * (
                p * option_values[up_moves + 1]
                + (1 - p) * option_values[up_moves]
            )

            if american:

                down_moves = step - up_moves

                current_stock = (
                    S * (u ** up_moves) * (d ** down_moves)
                )

                if option_type == "Call":
                    exercise_now = max(current_stock - K, 0)
                else:
                    exercise_now = max(K - current_stock, 0)

                value = max(exercise_now, continuation)

            else:

                value = continuation

            new_values.append(value)

        option_values = new_values

    return option_values[0]


# ==========================================
# 3. MONTE CARLO SIMULATION
# ==========================================

def monte_carlo_prices(S, K, T, r, sigma, q, simulations, seed):

    rng = np.random.default_rng(seed)

    # Generate random normal numbers

    z = rng.standard_normal(simulations)

    # Simulate stock prices at expiry

    final_prices = S * np.exp(
        (r - q - 0.5 * sigma**2) * T
        + sigma * math.sqrt(T) * z
    )

    # Calculate payoffs

    call_payoffs = np.maximum(final_prices - K, 0)
    put_payoffs = np.maximum(K - final_prices, 0)

    # Discount payoffs

    discount = math.exp(-r * T)

    discounted_calls = discount * call_payoffs
    discounted_puts = discount * put_payoffs

    # Calculate estimated prices

    call_price = np.mean(discounted_calls)
    put_price = np.mean(discounted_puts)

    # Calculate standard errors

    call_se = np.std(discounted_calls, ddof=1) / math.sqrt(simulations)
    put_se = np.std(discounted_puts, ddof=1) / math.sqrt(simulations)

    # Calculate 95% confidence intervals

    call_low = call_price - 1.96 * call_se
    call_high = call_price + 1.96 * call_se

    put_low = put_price - 1.96 * put_se
    put_high = put_price + 1.96 * put_se

    return (
        call_price, put_price,
        call_se, put_se,
        call_low, call_high,
        put_low, put_high
    )


# ==========================================
# 4. DASHBOARD TITLE
# ==========================================

st.title("Options Pricing Model Comparison")

st.write(
    "Compare Black-Scholes, Binomial Tree and Monte Carlo pricing."
)


# ==========================================
# 5. TAKE FINANCIAL INPUTS
# ==========================================

st.header("Option Parameters")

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


# ==========================================
# 6. MODEL SETTINGS
# ==========================================

st.header("Model Settings")

binomial_steps = st.slider(
    "Number of Binomial Steps",
    min_value=10,
    max_value=500,
    value=200,
    step=10
)

simulations = st.selectbox(
    "Number of Monte Carlo Simulations",
    [1000, 5000, 10000, 50000, 100000, 250000],
    index=4
)

seed = st.number_input(
    "Random Seed",
    min_value=0,
    value=42,
    step=1
)


# ==========================================
# 7. RUN ALL THREE MODELS
# ==========================================

if st.button("Compare Pricing Models"):

    T = days / 365
    r = rate / 100
    sigma = volatility / 100
    q = dividend / 100

    try:

        # ----------------------------------
        # A. BLACK-SCHOLES
        # ----------------------------------

        start = time.perf_counter()

        bs_call = black_scholes(
            S, K, T, r, sigma, q, "Call"
        )

        bs_put = black_scholes(
            S, K, T, r, sigma, q, "Put"
        )

        bs_time = time.perf_counter() - start

        # ----------------------------------
        # B. BINOMIAL EUROPEAN OPTIONS
        # ----------------------------------

        start = time.perf_counter()

        bin_call = binomial_price(
            S, K, T, r, sigma, q,
            binomial_steps, "Call"
        )

        bin_put = binomial_price(
            S, K, T, r, sigma, q,
            binomial_steps, "Put"
        )

        binomial_time = time.perf_counter() - start

        # ----------------------------------
        # C. BINOMIAL AMERICAN OPTIONS
        # ----------------------------------

        american_call = binomial_price(
            S, K, T, r, sigma, q,
            binomial_steps, "Call", american=True
        )

        american_put = binomial_price(
            S, K, T, r, sigma, q,
            binomial_steps, "Put", american=True
        )

        # ----------------------------------
        # D. MONTE CARLO
        # ----------------------------------

        start = time.perf_counter()

        mc = monte_carlo_prices(
            S, K, T, r, sigma, q,
            simulations, seed
        )

        monte_carlo_time = time.perf_counter() - start

        (
            mc_call, mc_put,
            call_se, put_se,
            call_low, call_high,
            put_low, put_high
        ) = mc

        # ==================================
        # 8. DISPLAY EUROPEAN PRICES
        # ==================================

        st.header("European Option Price Comparison")

        comparison = [

            {
                "Model": "Black-Scholes",
                "Call Price": f"{bs_call:.6f}",
                "Put Price": f"{bs_put:.6f}"
            },

            {
                "Model": "Binomial",
                "Call Price": f"{bin_call:.6f}",
                "Put Price": f"{bin_put:.6f}"
            },

            {
                "Model": "Monte Carlo",
                "Call Price": f"{mc_call:.6f}",
                "Put Price": f"{mc_put:.6f}"
            }

        ]

        st.table(comparison)

        # ==================================
        # 9. AMERICAN OPTION PRICES
        # ==================================

        st.header("American Option Prices")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "American Call",
                f"{american_call:.6f}"
            )

        with col2:
            st.metric(
                "American Put",
                f"{american_put:.6f}"
            )

        st.caption(
            "American options are calculated using the Binomial Tree."
        )

        # ==================================
        # 10. MONTE CARLO UNCERTAINTY
        # ==================================

        st.header("Monte Carlo Uncertainty")

        mc_results = [

            {
                "Option": "Call",
                "Price": f"{mc_call:.6f}",
                "Standard Error": f"{call_se:.6f}",
                "95% CI": f"[{call_low:.6f}, {call_high:.6f}]"
            },

            {
                "Option": "Put",
                "Price": f"{mc_put:.6f}",
                "Standard Error": f"{put_se:.6f}",
                "95% CI": f"[{put_low:.6f}, {put_high:.6f}]"
            }

        ]

        st.table(mc_results)

        # ==================================
        # 11. ABSOLUTE ERRORS
        # ==================================

        st.header("Absolute Error vs Black-Scholes")

        errors = [

            {
                "Model": "Binomial",
                "Call Error": f"{abs(bin_call - bs_call):.6f}",
                "Put Error": f"{abs(bin_put - bs_put):.6f}"
            },

            {
                "Model": "Monte Carlo",
                "Call Error": f"{abs(mc_call - bs_call):.6f}",
                "Put Error": f"{abs(mc_put - bs_put):.6f}"
            }

        ]

        st.table(errors)

        # ==================================
        # 12. COMPUTATION TIMES
        # ==================================

        st.header("Approximate Computation Times")

        timings = [

            {
                "Model": "Black-Scholes",
                "Time (seconds)": f"{bs_time:.6f}"
            },

            {
                "Model": "Binomial",
                "Time (seconds)": f"{binomial_time:.6f}"
            },

            {
                "Model": "Monte Carlo",
                "Time (seconds)": f"{monte_carlo_time:.6f}"
            }

        ]

        st.table(timings)

        st.caption(
            "Execution times depend on your computer and current workload."
        )

        st.success("All three pricing models have been compared!")

    except ValueError as error:

        st.error(str(error))