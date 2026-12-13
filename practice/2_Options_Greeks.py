import math

# 1. Standard Normal CDF
def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# 2. Standard Normal PDF
def normal_pdf(x):
    return math.exp(-x**2 / 2) / math.sqrt(2 * math.pi)


# 3. Calculate Option Prices and Greeks
def calculate(S, K, T, r, sigma, q):

    # Calculate d1 and d2
    d1 = (
        math.log(S / K) +
        (r - q + sigma**2 / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    # Option Prices
    call = (
        S * math.exp(-q*T) * normal_cdf(d1)
        - K * math.exp(-r*T) * normal_cdf(d2)
    )

    put = (
        K * math.exp(-r*T) * normal_cdf(-d2)
        - S * math.exp(-q*T) * normal_cdf(-d1)
    )

    # DELTA: Separate for Call and Put
    call_delta = math.exp(-q*T) * normal_cdf(d1)

    put_delta = math.exp(-q*T) * (normal_cdf(d1) - 1)

    # GAMMA: Same for Call and Put
    gamma = (
        math.exp(-q*T) * normal_pdf(d1)
        / (S * sigma * math.sqrt(T))
    )

    # VEGA: Same for Call and Put
    # Divided by 100 to get sensitivity per 1% change
    vega = (
        S * math.exp(-q*T) * normal_pdf(d1)
        * math.sqrt(T)
    ) / 100

    # THETA: Common part
    common_theta = (
        -S * math.exp(-q*T) * normal_pdf(d1)
        * sigma / (2 * math.sqrt(T))
    )

    # Separate Call and Put Theta
    # Divided by 365 to get daily Theta
    call_theta = (
        common_theta
        - r*K*math.exp(-r*T)*normal_cdf(d2)
        + q*S*math.exp(-q*T)*normal_cdf(d1)
    ) / 365

    put_theta = (
        common_theta
        + r*K*math.exp(-r*T)*normal_cdf(-d2)
        - q*S*math.exp(-q*T)*normal_cdf(-d1)
    ) / 365

    # RHO: Separate for Call and Put
    # Divided by 100 to get sensitivity per 1% change
    call_rho = (
        K*T*math.exp(-r*T)*normal_cdf(d2)
    ) / 100

    put_rho = (
        -K*T*math.exp(-r*T)*normal_cdf(-d2)
    ) / 100

    return {
        "Call Price": call,
        "Put Price": put,
        "Call Delta": call_delta,
        "Put Delta": put_delta,
        "Gamma": gamma,
        "Call Theta/day": call_theta,
        "Put Theta/day": put_theta,
        "Vega/1%": vega,
        "Call Rho/1%": call_rho,
        "Put Rho/1%": put_rho
    }


# 4. Take Inputs
print("\nBLACK-SCHOLES OPTIONS GREEKS CALCULATOR")
print("----------------------------------------")

S = float(input("Stock price: "))
K = float(input("Strike price: "))
days = float(input("Days to expiry: "))
r = float(input("Risk-free rate (%): ")) / 100
sigma = float(input("Volatility (%): ")) / 100
q = float(input("Dividend yield (%): ")) / 100

T = days / 365


# 5. Validate Inputs
if S <= 0 or K <= 0 or days < 0 or sigma < 0:
    raise ValueError("Invalid input. Check your values.")

elif days == 0:
    print("\nOption has expired.")
    print("Call Payoff:", max(S-K, 0))
    print("Put Payoff:", max(K-S, 0))
    print("Greeks are not calculated at expiry.")

elif sigma == 0:
    print("\nPositive volatility is required for this calculator.")

else:
    results = calculate(S, K, T, r, sigma, q)

    print("\n========== RESULTS ==========")

    for name, value in results.items():
        print(f"{name:18}: {value:.6f}")

    print("=============================")
