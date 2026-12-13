# Import Black-Scholes pricing function
from .black_scholes import black_scholes_price


# ==========================================
# IMPLIED VOLATILITY USING BISECTION
# ==========================================

def implied_volatility(
    S, K, T, r, q, market_price, option_type
):

    # Check inputs

    if S <= 0 or K <= 0:
        raise ValueError("Stock and strike prices must be positive.")

    if T <= 0:
        raise ValueError("Time to expiry must be positive.")

    if market_price < 0:
        raise ValueError("Market price cannot be negative.")

    if option_type.lower() not in ["call", "put"]:
        raise ValueError("Option type must be Call or Put.")

    # Initial volatility range

    low = 0.000001
    high = 5.0

    # Calculate prices at both ends of the range

    low_price = black_scholes_price(
        S, K, T, r, low, q, option_type
    )

    high_price = black_scholes_price(
        S, K, T, r, high, q, option_type
    )

    # Check whether the market price is achievable

    if market_price < low_price - 1e-8 or market_price > high_price + 1e-8:
        raise ValueError(
            "Market price is outside the supported range."
        )

    # Bisection iterations

    for i in range(200):

        # Calculate midpoint

        mid = (low + high) / 2

        # Calculate theoretical price using midpoint volatility

        model_price = black_scholes_price(
            S, K, T, r, mid, q, option_type
        )

        # Check accuracy

        if abs(model_price - market_price) < 1e-8:
            return mid

        # Adjust the volatility range

        if model_price < market_price:
            low = mid

        else:
            high = mid

    # Return final estimate

    return (low + high) / 2