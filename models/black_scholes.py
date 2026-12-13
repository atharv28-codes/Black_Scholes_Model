import math


# Standard normal cumulative distribution function

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


# Calculate Black-Scholes option price

def black_scholes_price(S, K, T, r, sigma, q, option_type):

    option_type = option_type.lower()

    if option_type not in ["call", "put"]:
        raise ValueError("Option type must be Call or Put.")

    if S <= 0 or K <= 0:
        raise ValueError("Stock and strike prices must be positive.")

    if T <= 0:

        if option_type == "call":
            return max(S - K, 0)
        else:
            return max(K - S, 0)

    if sigma <= 0:
        raise ValueError("Volatility must be positive.")

    # Calculate d1 and d2

    d1 = (
        math.log(S / K) + (r - q + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    # Calculate Call price

    if option_type == "call":

        price = (
            S * math.exp(-q * T) * normal_cdf(d1)
            - K * math.exp(-r * T) * normal_cdf(d2)
        )

    # Calculate Put price

    else:

        price = (
            K * math.exp(-r * T) * normal_cdf(-d2)
            - S * math.exp(-q * T) * normal_cdf(-d1)
        )

    return price