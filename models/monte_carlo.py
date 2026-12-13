import math
import numpy as np


# ==========================================
# MONTE CARLO OPTION PRICING
# ==========================================

def monte_carlo_prices(
    S, K, T, r, sigma, q, simulations, seed=42
):

    # Check inputs

    if S <= 0 or K <= 0:
        raise ValueError("Stock and strike prices must be positive.")

    if T <= 0 or sigma <= 0:
        raise ValueError("Time and volatility must be positive.")

    if simulations < 2:
        raise ValueError("At least 2 simulations are required.")

    if seed < 0:
        raise ValueError("Random seed cannot be negative.")

    # ======================================
    # 1. GENERATE RANDOM Z VALUES
    # ======================================

    rng = np.random.default_rng(seed)

    z = rng.standard_normal(simulations)

    # ======================================
    # 2. SIMULATE STOCK PRICES AT EXPIRY
    # ======================================

    final_prices = S * np.exp(
        (r - q - 0.5 * sigma**2) * T
        + sigma * math.sqrt(T) * z
    )

    # ======================================
    # 3. CALCULATE OPTION PAYOFFS
    # ======================================

    call_payoffs = np.maximum(final_prices - K, 0)

    put_payoffs = np.maximum(K - final_prices, 0)

    # ======================================
    # 4. DISCOUNT PAYOFFS TO TODAY
    # ======================================

    discount = math.exp(-r * T)

    discounted_calls = discount * call_payoffs

    discounted_puts = discount * put_payoffs

    # ======================================
    # 5. CALCULATE ESTIMATED PRICES
    # ======================================

    call_price = float(np.mean(discounted_calls))

    put_price = float(np.mean(discounted_puts))

    # ======================================
    # 6. CALCULATE STANDARD ERRORS
    # ======================================

    call_se = float(
        np.std(discounted_calls, ddof=1)
        / math.sqrt(simulations)
    )

    put_se = float(
        np.std(discounted_puts, ddof=1)
        / math.sqrt(simulations)
    )

    # ======================================
    # 7. CALCULATE 95% CONFIDENCE INTERVALS
    # ======================================

    call_low = call_price - 1.96 * call_se
    call_high = call_price + 1.96 * call_se

    put_low = put_price - 1.96 * put_se
    put_high = put_price + 1.96 * put_se

    # ======================================
    # 8. RETURN ALL RESULTS
    # ======================================

    return {
        "call_price": call_price,
        "put_price": put_price,
        "call_standard_error": call_se,
        "put_standard_error": put_se,
        "call_ci_low": call_low,
        "call_ci_high": call_high,
        "put_ci_low": put_low,
        "put_ci_high": put_high
    }