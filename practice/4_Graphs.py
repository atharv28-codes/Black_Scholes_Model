import math
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path


# ==========================================
# 1. DEFAULT INPUTS
# ==========================================

S_base = 100
K = 100
T = 1
r = 0.05
sigma = 0.20
q = 0

# Create folder to save graphs
folder = Path(__file__).resolve().parent / "graphs"
folder.mkdir(exist_ok=True)


# ==========================================
# 2. NORMAL DISTRIBUTION FUNCTIONS
# ==========================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def normal_pdf(x):
    return math.exp(-x**2 / 2) / math.sqrt(2 * math.pi)


# ==========================================
# 3. BLACK-SCHOLES PRICING
# ==========================================

def black_scholes(S, K, T, r, sigma, q):

    d1 = (
        math.log(S / K)
        + (r - q + sigma**2 / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    call = (
        S * math.exp(-q*T) * normal_cdf(d1)
        - K * math.exp(-r*T) * normal_cdf(d2)
    )

    put = (
        K * math.exp(-r*T) * normal_cdf(-d2)
        - S * math.exp(-q*T) * normal_cdf(-d1)
    )

    return call, put


# ==========================================
# 4. CALCULATE GREEKS
# ==========================================

def calculate_greeks(S, K, T, r, sigma, q):

    d1 = (
        math.log(S / K)
        + (r - q + sigma**2 / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    pdf = normal_pdf(d1)

    call_delta = math.exp(-q*T) * normal_cdf(d1)
    put_delta = math.exp(-q*T) * (normal_cdf(d1) - 1)

    gamma = math.exp(-q*T) * pdf / (S * sigma * math.sqrt(T))

    vega = S * math.exp(-q*T) * pdf * math.sqrt(T) / 100

    common = -S * math.exp(-q*T) * pdf * sigma / (2 * math.sqrt(T))

    call_theta = (
        common
        - r*K*math.exp(-r*T)*normal_cdf(d2)
        + q*S*math.exp(-q*T)*normal_cdf(d1)
    ) / 365

    put_theta = (
        common
        + r*K*math.exp(-r*T)*normal_cdf(-d2)
        - q*S*math.exp(-q*T)*normal_cdf(-d1)
    ) / 365

    call_rho = K*T*math.exp(-r*T)*normal_cdf(d2) / 100

    put_rho = -K*T*math.exp(-r*T)*normal_cdf(-d2) / 100

    return {
        "Call Delta": call_delta,
        "Put Delta": put_delta,
        "Gamma": gamma,
        "Call Theta": call_theta,
        "Put Theta": put_theta,
        "Vega": vega,
        "Call Rho": call_rho,
        "Put Rho": put_rho
    }


# ==========================================
# 5. GRAPH 1: PRICE VS STOCK PRICE
# ==========================================

stock_prices = np.linspace(50, 150, 101)

call_prices = []
put_prices = []

for S in stock_prices:
    call, put = black_scholes(float(S), K, T, r, sigma, q)
    call_prices.append(call)
    put_prices.append(put)

plt.figure(figsize=(8, 5))
plt.plot(stock_prices, call_prices, label="Call")
plt.plot(stock_prices, put_prices, label="Put")
plt.axvline(K, linestyle="--", label="Strike Price")

plt.title("Option Price vs Stock Price")
plt.xlabel("Stock Price")
plt.ylabel("Option Price")
plt.grid()
plt.legend()

plt.tight_layout()
plt.savefig(folder / "1_price_vs_stock.png", dpi=200)


# ==========================================
# 6. GRAPH 2: PRICE VS VOLATILITY
# ==========================================

volatilities = np.linspace(0.05, 0.80, 101)

call_prices = []
put_prices = []

for vol in volatilities:
    call, put = black_scholes(S_base, K, T, r, float(vol), q)
    call_prices.append(call)
    put_prices.append(put)

plt.figure(figsize=(8, 5))
plt.plot(volatilities*100, call_prices, label="Call")
plt.plot(volatilities*100, put_prices, label="Put")

plt.title("Option Price vs Volatility")
plt.xlabel("Volatility (%)")
plt.ylabel("Option Price")
plt.grid()
plt.legend()

plt.tight_layout()
plt.savefig(folder / "2_price_vs_volatility.png", dpi=200)


# ==========================================
# 7. GRAPH 3: PRICE VS TIME TO EXPIRY
# ==========================================

days = np.linspace(7, 365, 101)

call_prices = []
put_prices = []

for day in days:
    time = float(day) / 365
    call, put = black_scholes(S_base, K, time, r, sigma, q)
    call_prices.append(call)
    put_prices.append(put)

plt.figure(figsize=(8, 5))
plt.plot(days, call_prices, label="Call")
plt.plot(days, put_prices, label="Put")

plt.title("Option Price vs Time to Expiry")
plt.xlabel("Days Remaining")
plt.ylabel("Option Price")
plt.grid()
plt.legend()

plt.tight_layout()
plt.savefig(folder / "3_price_vs_expiry.png", dpi=200)


# ==========================================
# 8. GRAPH 4: PAYOFF AND PROFIT
# ==========================================

final_prices = np.linspace(50, 150, 101)

call_premium, put_premium = black_scholes(S_base, K, T, r, sigma, q)

call_payoff = []
put_payoff = []
call_profit = []
put_profit = []

for ST in final_prices:

    c_payoff = max(ST - K, 0)
    p_payoff = max(K - ST, 0)

    call_payoff.append(c_payoff)
    put_payoff.append(p_payoff)

    call_profit.append(c_payoff - call_premium)
    put_profit.append(p_payoff - put_premium)


fig, axes = plt.subplots(1, 2, figsize=(12, 5))

# Call
axes[0].plot(final_prices, call_payoff, label="Call Payoff")
axes[0].plot(final_prices, call_profit, label="Call Profit")
axes[0].axvline(K, linestyle="--", label="Strike")
axes[0].axvline(K + call_premium, linestyle=":", label="Breakeven")
axes[0].axhline(0, color="black", linewidth=0.8)
axes[0].set_title("Long Call")
axes[0].set_xlabel("Stock Price at Expiry")
axes[0].set_ylabel("Payoff / Profit")
axes[0].grid()
axes[0].legend()

# Put
axes[1].plot(final_prices, put_payoff, label="Put Payoff")
axes[1].plot(final_prices, put_profit, label="Put Profit")
axes[1].axvline(K, linestyle="--", label="Strike")
axes[1].axvline(K - put_premium, linestyle=":", label="Breakeven")
axes[1].axhline(0, color="black", linewidth=0.8)
axes[1].set_title("Long Put")
axes[1].set_xlabel("Stock Price at Expiry")
axes[1].set_ylabel("Payoff / Profit")
axes[1].grid()
axes[1].legend()

plt.tight_layout()
plt.savefig(folder / "4_payoff_and_profit.png", dpi=200)


# ==========================================
# 9. GRAPH 5: GREEKS VS STOCK PRICE
# ==========================================

stock_prices = np.linspace(50, 150, 101)

greek_values = {
    "Call Delta": [],
    "Put Delta": [],
    "Gamma": [],
    "Call Theta": [],
    "Put Theta": [],
    "Vega": [],
    "Call Rho": [],
    "Put Rho": []
}

for S in stock_prices:

    values = calculate_greeks(float(S), K, T, r, sigma, q)

    for name in greek_values:
        greek_values[name].append(values[name])


fig, axes = plt.subplots(5, 1, figsize=(9, 14), sharex=True)

axes[0].plot(stock_prices, greek_values["Call Delta"], label="Call Delta")
axes[0].plot(stock_prices, greek_values["Put Delta"], label="Put Delta")
axes[0].set_title("Delta vs Stock Price")

axes[1].plot(stock_prices, greek_values["Gamma"], label="Gamma")
axes[1].set_title("Gamma vs Stock Price")

axes[2].plot(stock_prices, greek_values["Call Theta"], label="Call Theta")
axes[2].plot(stock_prices, greek_values["Put Theta"], label="Put Theta")
axes[2].set_title("Theta vs Stock Price")

axes[3].plot(stock_prices, greek_values["Vega"], label="Vega")
axes[3].set_title("Vega vs Stock Price")

axes[4].plot(stock_prices, greek_values["Call Rho"], label="Call Rho")
axes[4].plot(stock_prices, greek_values["Put Rho"], label="Put Rho")
axes[4].set_title("Rho vs Stock Price")
axes[4].set_xlabel("Stock Price")

for ax in axes:
    ax.axvline(K, linestyle="--", label="Strike Price")
    ax.grid()
    ax.legend()

plt.tight_layout()
plt.savefig(folder / "5_greeks_vs_stock.png", dpi=200)


# ==========================================
# 10. GRAPH 6: PRICE HEATMAPS
# ==========================================

stock_values = np.linspace(70, 130, 60)
volatility_values = np.linspace(0.05, 0.80, 60)

call_grid = []
put_grid = []

for vol in volatility_values:

    call_row = []
    put_row = []

    for S in stock_values:

        call, put = black_scholes(
            float(S), K, T, r, float(vol), q
        )

        call_row.append(call)
        put_row.append(put)

    call_grid.append(call_row)
    put_grid.append(put_row)


fig, axes = plt.subplots(1, 2, figsize=(12, 5))

call_image = axes[0].imshow(
    call_grid,
    origin="lower",
    aspect="auto",
    extent=[70, 130, 5, 80]
)

axes[0].set_title("Call Price Heatmap")
axes[0].set_xlabel("Stock Price")
axes[0].set_ylabel("Volatility (%)")
fig.colorbar(call_image, ax=axes[0], label="Call Price")


put_image = axes[1].imshow(
    put_grid,
    origin="lower",
    aspect="auto",
    extent=[70, 130, 5, 80]
)

axes[1].set_title("Put Price Heatmap")
axes[1].set_xlabel("Stock Price")
axes[1].set_ylabel("Volatility (%)")
fig.colorbar(put_image, ax=axes[1], label="Put Price")

plt.tight_layout()
plt.savefig(folder / "6_price_heatmaps.png", dpi=200)


# ==========================================
# 11. FINISH
# ==========================================

print("All six graphs have been generated!")
print("Check the 'graphs' folder in your project.")

plt.show()
