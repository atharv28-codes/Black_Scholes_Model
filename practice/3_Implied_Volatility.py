import math


# ==========================================
# STEP 1: Standard Normal CDF
# ==========================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# ==========================================
# STEP 2: Black-Scholes Pricing Function
# ==========================================

def black_scholes_price(S, K, T, r, sigma, q, option_type):

    d1 = (
        math.log(S / K)
        + (r - q + sigma**2 / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    if option_type == "call":

        price = (
            S * math.exp(-q*T) * normal_cdf(d1)
            - K * math.exp(-r*T) * normal_cdf(d2)
        )

    else:

        price = (
            K * math.exp(-r*T) * normal_cdf(-d2)
            - S * math.exp(-q*T) * normal_cdf(-d1)
        )

    return price


# ==========================================
# STEP 3: Implied Volatility Using Bisection
# ==========================================

def implied_volatility(S, K, T, r, q, market_price, option_type):

    # Find valid theoretical price boundaries
    if option_type == "call":

        lower_bound = max(
            S * math.exp(-q*T) - K * math.exp(-r*T), 0
        )

        upper_bound = S * math.exp(-q*T)

    else:

        lower_bound = max(
            K * math.exp(-r*T) - S * math.exp(-q*T), 0
        )

        upper_bound = K * math.exp(-r*T)

    if not lower_bound < market_price < upper_bound:
        raise ValueError("Market price is outside valid price bounds.")

    # Initial volatility range
    low = 0.00000001
    high = 1.0

    # Check prices at the boundaries
    price_low = black_scholes_price(
        S, K, T, r, low, q, option_type
    )

    price_high = black_scholes_price(
        S, K, T, r, high, q, option_type
    )

    # Increase upper bound if required
    while price_high < market_price and high < 10:

        high = min(high * 2, 10)

        price_high = black_scholes_price(
            S, K, T, r, high, q, option_type
        )

    if price_low > market_price or price_high < market_price:
        raise ValueError("Could not find a valid volatility range.")

    # Bisection settings
    tolerance = 0.00000001

    # Repeat the calculation
    for iteration in range(1, 201):

        mid = (low + high) / 2

        calculated_price = black_scholes_price(
            S, K, T, r, mid, q, option_type
        )

        difference = calculated_price - market_price

        # Check whether we found the answer
        if abs(difference) < tolerance:

            return mid, iteration, calculated_price

        # Adjust the range
        if difference < 0:

            low = mid

        else:

            high = mid

    raise ValueError("Calculation did not converge.")


# ==========================================
# STEP 4: Take Inputs
# ==========================================

print("\nIMPLIED VOLATILITY CALCULATOR")
print("--------------------------------")

S = float(input("Stock price: "))
K = float(input("Strike price: "))

days = float(input("Days to expiry: "))
T = days / 365

r = float(input("Risk-free rate (%): ")) / 100

q = float(input("Dividend yield (%): ")) / 100

market_price = float(input("Market option price: "))

option_type = input("Option type (call/put): ").strip().lower()


# ==========================================
# STEP 5: Validate Inputs and Calculate
# ==========================================

if S <= 0 or K <= 0 or days <= 0 or market_price <= 0:

    raise ValueError("Prices and time must be positive.")

if option_type not in ["call", "put"]:

    raise ValueError("Enter call or put.")

iv, iterations, theoretical_price = implied_volatility(
    S, K, T, r, q, market_price, option_type
)


# ==========================================
# STEP 6: Display Results
# ==========================================

print("\n========== RESULTS ==========")

print(f"Option Type: {option_type.upper()}")

print(f"Market Price: {market_price:.6f}")

print(f"Theoretical Price: {theoretical_price:.6f}")

print(f"Implied Volatility: {iv*100:.4f}%")

print(f"Iterations: {iterations}")

print("=============================")
