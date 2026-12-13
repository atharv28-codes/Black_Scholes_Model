import time

import matplotlib.pyplot as plt
import streamlit as st

# ==========================================
# 1. IMPORT OUR PROJECT MODULES
# ==========================================

from models.black_scholes import black_scholes_price
from models.greeks import calculate_greeks
from models.implied_volatility import implied_volatility
from models.binomial import binomial_price
from models.monte_carlo import monte_carlo_prices

from visualisations.graphs import (
    plot_price_vs_stock,
    plot_price_vs_volatility,
    plot_price_vs_time,
    plot_payoff_profit,
    plot_greeks_vs_stock,
    plot_price_heatmaps,
)


# ==========================================
# 2. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Black-Scholes Options Analyser",
    page_icon="📈",
    layout="wide",
)


# ==========================================
# 3. PROJECT SETTINGS
# ==========================================

# Keep the random sequence reproducible.
# This is not a financial input, so the user
# does not need to change it from the dashboard.

RANDOM_SEED = 42


# ==========================================
# 4. SIDEBAR AND NAVIGATION
# ==========================================

st.sidebar.title("Options Analyser")
st.sidebar.caption("Black-Scholes model and pricing tools")

page = st.sidebar.radio(
    "Navigation",
    [
        "Option Pricing",
        "Greeks",
        "Implied Volatility",
        "Graphs",
        "Model Comparison",
    ],
)


# ==========================================
# 5. COMMON MARKET INPUTS
# ==========================================

st.sidebar.header("Market Parameters")

S = st.sidebar.number_input(
    "Stock Price (S)",
    min_value=0.01,
    value=100.0,
    step=1.0,
)

K = st.sidebar.number_input(
    "Strike Price (K)",
    min_value=0.01,
    value=100.0,
    step=1.0,
)

days = st.sidebar.number_input(
    "Days to Expiry",
    min_value=1,
    value=365,
    step=1,
)

rate = st.sidebar.number_input(
    "Risk-free Rate (%)",
    value=5.0,
    step=0.25,
    format="%.2f",
)

volatility = st.sidebar.number_input(
    "Volatility (%)",
    min_value=0.1,
    value=20.0,
    step=0.5,
    format="%.2f",
)

dividend = st.sidebar.number_input(
    "Dividend Yield (%)",
    value=0.0,
    step=0.25,
    format="%.2f",
)


# Convert user inputs to the units expected by our pricing functions.

T = days / 365
r = rate / 100
sigma = volatility / 100
q = dividend / 100

st.sidebar.divider()

st.sidebar.caption(
    "Educational tool. Prices are model estimates, not market quotes."
)


# ==========================================
# 6. OPTION PRICING PAGE
# ==========================================

if page == "Option Pricing":

    st.title("Black-Scholes Option Calculator")

    st.write(
        "Calculate theoretical European Call and Put option prices."
    )

    call_price = black_scholes_price(
        S, K, T, r, sigma, q, "call"
    )

    put_price = black_scholes_price(
        S, K, T, r, sigma, q, "put"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "European Call Price",
            f"{call_price:.4f}"
        )

    with col2:
        st.metric(
            "European Put Price",
            f"{put_price:.4f}"
        )

    st.subheader("Price Summary")

    st.table(
        [
            {
                "Option": "Call",
                "Theoretical Price": f"{call_price:.6f}"
            },
            {
                "Option": "Put",
                "Theoretical Price": f"{put_price:.6f}"
            },
        ]
    )

    st.caption(
        "The Black-Scholes formula here prices European options."
    )


# ==========================================
# 7. GREEKS PAGE
# ==========================================

elif page == "Greeks":

    st.title("Option Greeks")

    st.write(
        "Measure how option prices respond to changes in market variables."
    )

    results = calculate_greeks(
        S, K, T, r, sigma, q
    )

    greeks_data = [

        {
            "Greek": "Delta",
            "Call": f"{results['call_delta']:.4f}",
            "Put": f"{results['put_delta']:.4f}",
            "Meaning": "Sensitivity to stock price",
        },

        {
            "Greek": "Gamma",
            "Call": f"{results['gamma']:.4f}",
            "Put": f"{results['gamma']:.4f}",
            "Meaning": "Change in Delta",
        },

        {
            "Greek": "Theta (daily)",
            "Call": f"{results['call_theta_daily']:.4f}",
            "Put": f"{results['put_theta_daily']:.4f}",
            "Meaning": "Daily time decay",
        },

        {
            "Greek": "Vega (per 1%)",
            "Call": f"{results['vega_per_1pct']:.4f}",
            "Put": f"{results['vega_per_1pct']:.4f}",
            "Meaning": "Sensitivity to volatility",
        },

        {
            "Greek": "Rho (per 1%)",
            "Call": f"{results['call_rho_per_1pct']:.4f}",
            "Put": f"{results['put_rho_per_1pct']:.4f}",
            "Meaning": "Sensitivity to interest rate",
        },

    ]

    st.table(greeks_data)

    st.caption(
        "Theta is per day. Vega and Rho are per one percentage-point change."
    )


# ==========================================
# 8. IMPLIED VOLATILITY PAGE
# ==========================================

elif page == "Implied Volatility":

    st.title("Implied Volatility Calculator")

    st.write(
        "Find the volatility implied by an observed option premium."
    )

    option_type = st.selectbox(
        "Option Type",
        ["Call", "Put"]
    )

    market_price = st.number_input(
        "Market Option Premium",
        min_value=0.0,
        value=12.0,
        step=0.1,
        format="%.4f",
    )

    if st.button("Calculate Implied Volatility"):

        try:

            iv = implied_volatility(
                S, K, T, r, q, market_price, option_type
            )

            theoretical_price = black_scholes_price(
                S, K, T, r, iv, q, option_type
            )

            st.success("Implied volatility calculated.")

            st.metric(
                "Implied Volatility",
                f"{iv * 100:.4f}%"
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Market Premium",
                    f"{market_price:.6f}"
                )

            with col2:
                st.metric(
                    "Model Price at IV",
                    f"{theoretical_price:.6f}"
                )

            st.caption(
                "The implied volatility is the volatility that makes the "
                "Black-Scholes price match the entered premium, within "
                "the solver tolerance."
            )

        except ValueError as error:

            st.error(str(error))


# ==========================================
# 9. GRAPHS PAGE
# ==========================================

elif page == "Graphs":

    st.title("Options Visualisations")

    st.write(
        "Explore how option prices, payoffs and Greeks behave."
    )

    graph_choice = st.selectbox(
        "Select a Graph",
        [
            "Price vs Stock Price",
            "Price vs Volatility",
            "Price vs Time",
            "Payoff and Profit",
            "Greeks vs Stock Price",
            "Option Price Heatmaps",
        ],
    )

    if graph_choice == "Price vs Stock Price":

        fig = plot_price_vs_stock(
            S, K, T, r, sigma, q
        )

    elif graph_choice == "Price vs Volatility":

        fig = plot_price_vs_volatility(
            S, K, T, r, sigma, q
        )

    elif graph_choice == "Price vs Time":

        fig = plot_price_vs_time(
            S, K, days, r, sigma, q
        )

    elif graph_choice == "Payoff and Profit":

        fig = plot_payoff_profit(
            S, K, T, r, sigma, q
        )

    elif graph_choice == "Greeks vs Stock Price":

        fig = plot_greeks_vs_stock(
            S, K, T, r, sigma, q
        )

    else:

        fig = plot_price_heatmaps(
            S, K, T, r, sigma, q
        )

    st.pyplot(fig)

    plt.close(fig)


# ==========================================
# 10. MODEL COMPARISON PAGE
# ==========================================

elif page == "Model Comparison":

    st.title("Options Pricing Model Comparison")

    st.write(
        "Compare Black-Scholes, Binomial Tree and Monte Carlo results."
    )

    binomial_steps = st.slider(
        "Number of Binomial Steps",
        min_value=10,
        max_value=500,
        value=200,
        step=10,
    )

    simulations = st.selectbox(
        "Number of Monte Carlo Simulations",
        [1_000, 5_000, 10_000, 50_000, 100_000, 250_000],
        index=4,
    )

    st.caption(
        "Monte Carlo uses a fixed internal random seed so the same "
        "settings produce reproducible results."
    )

    if st.button("Compare Models"):

        try:

            # ----------------------------------
            # A. BLACK-SCHOLES
            # ----------------------------------

            start = time.perf_counter()

            bs_call = black_scholes_price(
                S, K, T, r, sigma, q, "call"
            )

            bs_put = black_scholes_price(
                S, K, T, r, sigma, q, "put"
            )

            bs_time = time.perf_counter() - start

            # ----------------------------------
            # B. BINOMIAL EUROPEAN OPTIONS
            # ----------------------------------

            start = time.perf_counter()

            bin_call = binomial_price(
                S, K, T, r, sigma, q,
                binomial_steps, "call"
            )

            bin_put = binomial_price(
                S, K, T, r, sigma, q,
                binomial_steps, "put"
            )

            bin_time = time.perf_counter() - start

            # ----------------------------------
            # C. BINOMIAL AMERICAN OPTIONS
            # ----------------------------------

            american_call = binomial_price(
                S, K, T, r, sigma, q,
                binomial_steps, "call", american=True
            )

            american_put = binomial_price(
                S, K, T, r, sigma, q,
                binomial_steps, "put", american=True
            )

            # ----------------------------------
            # D. MONTE CARLO
            # ----------------------------------

            start = time.perf_counter()

            mc = monte_carlo_prices(
                S, K, T, r, sigma, q,
                simulations, RANDOM_SEED
            )

            mc_time = time.perf_counter() - start

            # ----------------------------------
            # E. EUROPEAN PRICE COMPARISON
            # ----------------------------------

            st.subheader("European Option Prices")

            st.table(
                [
                    {
                        "Model": "Black-Scholes",
                        "Call": f"{bs_call:.6f}",
                        "Put": f"{bs_put:.6f}",
                    },

                    {
                        "Model": "Binomial",
                        "Call": f"{bin_call:.6f}",
                        "Put": f"{bin_put:.6f}",
                    },

                    {
                        "Model": "Monte Carlo",
                        "Call": f"{mc['call_price']:.6f}",
                        "Put": f"{mc['put_price']:.6f}",
                    },
                ]
            )

            # ----------------------------------
            # F. AMERICAN OPTION PRICES
            # ----------------------------------

            st.subheader("American Option Prices")

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "American Call (Binomial)",
                    f"{american_call:.6f}"
                )

            with col2:

                st.metric(
                    "American Put (Binomial)",
                    f"{american_put:.6f}"
                )

            # ----------------------------------
            # G. MONTE CARLO UNCERTAINTY
            # ----------------------------------

            st.subheader("Monte Carlo Uncertainty")

            st.table(
                [
                    {
                        "Option": "Call",
                        "Estimated Price": f"{mc['call_price']:.6f}",
                        "Standard Error": f"{mc['call_standard_error']:.6f}",
                        "Approx. 95% CI": (
                            f"[{mc['call_ci_low']:.6f}, "
                            f"{mc['call_ci_high']:.6f}]"
                        ),
                    },

                    {
                        "Option": "Put",
                        "Estimated Price": f"{mc['put_price']:.6f}",
                        "Standard Error": f"{mc['put_standard_error']:.6f}",
                        "Approx. 95% CI": (
                            f"[{mc['put_ci_low']:.6f}, "
                            f"{mc['put_ci_high']:.6f}]"
                        ),
                    },
                ]
            )

            st.caption(
                "The confidence intervals use the normal approximation: "
                "estimated price ± 1.96 × standard error."
            )

            # ----------------------------------
            # H. NUMERICAL DIFFERENCES
            # ----------------------------------

            st.subheader(
                "Absolute Numerical Difference vs Black-Scholes"
            )

            st.table(
                [
                    {
                        "Model": "Binomial",
                        "Call Difference": f"{abs(bin_call - bs_call):.6f}",
                        "Put Difference": f"{abs(bin_put - bs_put):.6f}",
                    },

                    {
                        "Model": "Monte Carlo",
                        "Call Difference": f"{abs(mc['call_price'] - bs_call):.6f}",
                        "Put Difference": f"{abs(mc['put_price'] - bs_put):.6f}",
                    },
                ]
            )

            st.caption(
                "Black-Scholes is the European-option benchmark in this "
                "comparison. These differences measure numerical agreement "
                "with that benchmark, not real-world market pricing error "
                "or Black-Scholes model error."
            )

            # ----------------------------------
            # I. COMPUTATION TIMES
            # ----------------------------------

            st.subheader("Approximate Computation Times")

            st.table(
                [
                    {
                        "Model": "Black-Scholes (Call + Put)",
                        "Time (seconds)": f"{bs_time:.6f}",
                    },

                    {
                        "Model": "Binomial European (Call + Put)",
                        "Time (seconds)": f"{bin_time:.6f}",
                    },

                    {
                        "Model": "Monte Carlo (Call + Put)",
                        "Time (seconds)": f"{mc_time:.6f}",
                    },
                ]
            )

            st.caption(
                "These are approximate timings for the displayed calculations; "
                "they vary with computer workload. American Binomial calculations "
                "are not included in the Binomial timing."
            )

            st.info(
                "Monte Carlo here prices European options using simulated "
                "expiry prices. American options are priced using the "
                "Binomial Tree, which accounts for possible early exercise."
            )

            st.success("Model comparison completed.")

        except ValueError as error:

            st.error(str(error))


# ==========================================
# 11. SIDEBAR FOOTER
# ==========================================

st.sidebar.divider()

st.sidebar.caption(
    "Black-Scholes Options Analyser | Educational Project"
)
