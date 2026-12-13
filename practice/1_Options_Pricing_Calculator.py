import math

# Step 1: Standard normal cumulative distribution function
def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

# Step 2: Black-Scholes pricing function
def black_scholes(S, K, T, r, sigma, q):

    # Input Validation
    if S <= 0 or K <= 0:
        raise ValueError("Stock price and strike price must be positive.")

    if T < 0:
        raise ValueError("Time cannot be negative.")

    if sigma <= 0:
        raise ValueError("Volatility must be positive.")

    # If the option has reached expiry, calculate its payoff
    # At expiration, the option's value is simply its payoff.
    if T == 0:
        call = max(S - K, 0)
        put = max(K - S, 0)
        return call, put, None, None

    # Step 3: Calculate d1 and d2
    d1 = (
        math.log(S / K) +
        (r - q + (sigma ** 2) / 2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    # Step 4: Calculate Call Option Price
    call = (
        S * math.exp(-q * T) * normal_cdf(d1)
        - K * math.exp(-r * T) * normal_cdf(d2)
    )

    # Step 5: Calculate Put Option Price
    put = (
        K * math.exp(-r * T) * normal_cdf(-d2)
        - S * math.exp(-q * T) * normal_cdf(-d1)
    )

    return call, put, d1, d2

# Step 6: Take inputs from the user

print("BLACK-SCHOLES OPTION PRICE CALCULATOR")
print("--------------------------------------")

S = float(input("Current stock price: "))
K = float(input("Strike price: "))

days = float(input("Days until expiry: "))
T = days / 365

r = float(input("Risk-free rate (%): ")) / 100

sigma = float(input("Annual volatility (%): ")) / 100

q = float(input("Dividend yield (%) (enter 0 if none): ")) / 100

# Step 7: Calculate and display results

call, put, d1, d2 = black_scholes(S, K, T, r, sigma, q)

print("\nRESULTS")
print("--------------------------------------")

print(f"European Call Price: {call:.4f}")
print(f"European Put Price:  {put:.4f}")

if d1 is not None:
    print(f"d1: {d1:.4f}")
    print(f"d2: {d2:.4f}")

print("--------------------------------------")