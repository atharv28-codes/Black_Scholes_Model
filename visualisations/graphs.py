import numpy as np
import matplotlib.pyplot as plt

from models.black_scholes import black_scholes_price
from models.greeks import calculate_greeks


# ==========================================
# 1. PRICE VS STOCK PRICE
# ==========================================

def plot_price_vs_stock(S, K, T, r, sigma, q):

    stock_values = np.linspace(
        max(0.01, 0.5 * S),
        1.5 * S,
        60
    )

    call_prices = []
    put_prices = []

    for stock in stock_values:

        call = black_scholes_price(
            stock, K, T, r, sigma, q, "call"
        )

        put = black_scholes_price(
            stock, K, T, r, sigma, q, "put"
        )

        call_prices.append(call)
        put_prices.append(put)

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(stock_values, call_prices, label="Call Price")
    ax.plot(stock_values, put_prices, label="Put Price")

    ax.set_title("Option Price vs Stock Price")
    ax.set_xlabel("Stock Price")
    ax.set_ylabel("Option Price")

    ax.legend()
    ax.grid(True)

    fig.tight_layout()

    return fig


# ==========================================
# 2. PRICE VS VOLATILITY
# ==========================================

def plot_price_vs_volatility(S, K, T, r, sigma, q):

    volatility_values = np.linspace(
        0.05,
        max(0.80, 1.5 * sigma),
        60
    )

    call_prices = []
    put_prices = []

    for vol in volatility_values:

        call = black_scholes_price(
            S, K, T, r, vol, q, "call"
        )

        put = black_scholes_price(
            S, K, T, r, vol, q, "put"
        )

        call_prices.append(call)
        put_prices.append(put)

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        volatility_values * 100,
        call_prices,
        label="Call Price"
    )

    ax.plot(
        volatility_values * 100,
        put_prices,
        label="Put Price"
    )

    ax.set_title("Option Price vs Volatility")
    ax.set_xlabel("Volatility (%)")
    ax.set_ylabel("Option Price")

    ax.legend()
    ax.grid(True)

    fig.tight_layout()

    return fig


# ==========================================
# 3. PRICE VS TIME TO EXPIRY
# ==========================================

def plot_price_vs_time(S, K, days, r, sigma, q):

    max_days = max(365, 2 * days)

    time_values = np.linspace(1, max_days, 60)

    call_prices = []
    put_prices = []

    for time_days in time_values:

        T = time_days / 365

        call = black_scholes_price(
            S, K, T, r, sigma, q, "call"
        )

        put = black_scholes_price(
            S, K, T, r, sigma, q, "put"
        )

        call_prices.append(call)
        put_prices.append(put)

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(time_values, call_prices, label="Call Price")
    ax.plot(time_values, put_prices, label="Put Price")

    ax.set_title("Option Price vs Time to Expiry")
    ax.set_xlabel("Days to Expiry")
    ax.set_ylabel("Option Price")

    ax.legend()
    ax.grid(True)

    fig.tight_layout()

    return fig


# ==========================================
# 4. PAYOFF AND PROFIT DIAGRAMS
# ==========================================

def plot_payoff_profit(S, K, T, r, sigma, q):

    # Calculate current option premiums

    call_premium = black_scholes_price(
        S, K, T, r, sigma, q, "call"
    )

    put_premium = black_scholes_price(
        S, K, T, r, sigma, q, "put"
    )

    # Generate possible stock prices at expiry

    final_prices = np.linspace(
        0,
        2 * max(S, K),
        100
    )

    # Calculate payoffs

    call_payoff = np.maximum(final_prices - K, 0)

    put_payoff = np.maximum(K - final_prices, 0)

    # Calculate profits

    call_profit = call_payoff - call_premium

    put_profit = put_payoff - put_premium

    # Create two graphs

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    # Payoff graph

    axes[0].plot(
        final_prices,
        call_payoff,
        label="Call Payoff"
    )

    axes[0].plot(
        final_prices,
        put_payoff,
        label="Put Payoff"
    )

    axes[0].set_title("Option Payoffs")
    axes[0].set_xlabel("Stock Price at Expiry")
    axes[0].set_ylabel("Payoff")
    axes[0].legend()
    axes[0].grid(True)

    # Profit graph

    axes[1].plot(
        final_prices,
        call_profit,
        label="Call Profit"
    )

    axes[1].plot(
        final_prices,
        put_profit,
        label="Put Profit"
    )

    axes[1].axhline(0, linestyle="--")

    axes[1].set_title("Option Profits")
    axes[1].set_xlabel("Stock Price at Expiry")
    axes[1].set_ylabel("Profit")

    axes[1].legend()
    axes[1].grid(True)

    fig.tight_layout()

    return fig


# ==========================================
# 5. GREEKS VS STOCK PRICE
# ==========================================

def plot_greeks_vs_stock(S, K, T, r, sigma, q):

    stock_values = np.linspace(
        max(0.01, 0.5 * S),
        1.5 * S,
        60
    )

    # Lists to store Greek values

    call_delta = []
    put_delta = []
    gamma = []
    call_theta = []
    put_theta = []
    vega = []
    call_rho = []
    put_rho = []

    # Calculate Greeks for every stock price

    for stock in stock_values:

        results = calculate_greeks(
            stock, K, T, r, sigma, q
        )

        call_delta.append(results["call_delta"])
        put_delta.append(results["put_delta"])

        gamma.append(results["gamma"])

        call_theta.append(results["call_theta_daily"])
        put_theta.append(results["put_theta_daily"])

        vega.append(results["vega_per_1pct"])

        call_rho.append(results["call_rho_per_1pct"])
        put_rho.append(results["put_rho_per_1pct"])

    # Create five separate graphs

    fig, axes = plt.subplots(3, 2, figsize=(12, 10))

    # Delta

    axes[0, 0].plot(
        stock_values, call_delta, label="Call Delta"
    )

    axes[0, 0].plot(
        stock_values, put_delta, label="Put Delta"
    )

    axes[0, 0].set_title("Delta vs Stock Price")
    axes[0, 0].legend()

    # Gamma

    axes[0, 1].plot(stock_values, gamma)

    axes[0, 1].set_title("Gamma vs Stock Price")

    # Theta

    axes[1, 0].plot(
        stock_values, call_theta, label="Call Theta"
    )

    axes[1, 0].plot(
        stock_values, put_theta, label="Put Theta"
    )

    axes[1, 0].set_title("Daily Theta vs Stock Price")
    axes[1, 0].legend()

    # Vega

    axes[1, 1].plot(stock_values, vega)

    axes[1, 1].set_title("Vega vs Stock Price")

    # Rho

    axes[2, 0].plot(
        stock_values, call_rho, label="Call Rho"
    )

    axes[2, 0].plot(
        stock_values, put_rho, label="Put Rho"
    )

    axes[2, 0].set_title("Rho vs Stock Price")
    axes[2, 0].legend()

    # Hide the unused sixth graph area

    axes[2, 1].axis("off")

    # Label all graphs

    for ax in axes.flatten():

        if ax.get_visible():
            ax.set_xlabel("Stock Price")
            ax.grid(True)

    fig.suptitle("Option Greeks vs Stock Price")

    fig.tight_layout()

    return fig


# ==========================================
# 6. CALL AND PUT PRICE HEATMAPS
# ==========================================

def plot_price_heatmaps(S, K, T, r, sigma, q):

    stock_values = np.linspace(
        max(0.01, 0.5 * S),
        1.5 * S,
        35
    )

    volatility_values = np.linspace(
        0.05,
        max(0.80, 1.5 * sigma),
        35
    )

    # Create two-dimensional grids

    stock_grid, volatility_grid = np.meshgrid(
        stock_values,
        volatility_values
    )

    call_grid = np.zeros_like(stock_grid)
    put_grid = np.zeros_like(stock_grid)

    # Calculate prices at every grid point

    for i in range(len(volatility_values)):

        for j in range(len(stock_values)):

            stock = stock_grid[i, j]

            vol = volatility_grid[i, j]

            call_grid[i, j] = black_scholes_price(
                stock, K, T, r, vol, q, "call"
            )

            put_grid[i, j] = black_scholes_price(
                stock, K, T, r, vol, q, "put"
            )

    # Create two heatmaps

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    call_plot = axes[0].contourf(
        stock_grid,
        volatility_grid * 100,
        call_grid,
        levels=20
    )

    axes[0].set_title("European Call Price Heatmap")
    axes[0].set_xlabel("Stock Price")
    axes[0].set_ylabel("Volatility (%)")

    fig.colorbar(call_plot, ax=axes[0], label="Call Price")

    put_plot = axes[1].contourf(
        stock_grid,
        volatility_grid * 100,
        put_grid,
        levels=20
    )

    axes[1].set_title("European Put Price Heatmap")
    axes[1].set_xlabel("Stock Price")
    axes[1].set_ylabel("Volatility (%)")

    fig.colorbar(put_plot, ax=axes[1], label="Put Price")

    fig.tight_layout()

    return fig