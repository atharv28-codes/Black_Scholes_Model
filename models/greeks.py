import math

# Import normal_cdf from our Black-Scholes module
from .black_scholes import normal_cdf


# ==========================================
# 1. NORMAL PDF
# ==========================================

def normal_pdf(x):
    return math.exp(-0.5 * x**2) / math.sqrt(2 * math.pi)


# ==========================================
# 2. CALCULATE ALL FIVE GREEKS
# ==========================================

def calculate_greeks(S, K, T, r, sigma, q):

    if S <= 0 or K <= 0:
        raise ValueError("Stock and strike prices must be positive.")

    if T <= 0 or sigma <= 0:
        raise ValueError("Time and volatility must be positive.")

    # Calculate d1 and d2

    d1 = (
        math.log(S / K) + (r - q + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    pdf = normal_pdf(d1)

    # ======================================
    # DELTA
    # ======================================

    call_delta = math.exp(-q * T) * normal_cdf(d1)

    put_delta = math.exp(-q * T) * (normal_cdf(d1) - 1)

    # ======================================
    # GAMMA
    # ======================================

    gamma = (
        math.exp(-q * T) * pdf
        / (S * sigma * math.sqrt(T))
    )

    # ======================================
    # THETA
    # ======================================

    common = (
        -S * math.exp(-q * T) * pdf * sigma
        / (2 * math.sqrt(T))
    )

    call_theta = (
        common
        - r * K * math.exp(-r * T) * normal_cdf(d2)
        + q * S * math.exp(-q * T) * normal_cdf(d1)
    ) / 365

    put_theta = (
        common
        + r * K * math.exp(-r * T) * normal_cdf(-d2)
        - q * S * math.exp(-q * T) * normal_cdf(-d1)
    ) / 365

    # ======================================
    # VEGA (PER 1% VOLATILITY CHANGE)
    # ======================================

    vega = (
        S * math.exp(-q * T) * pdf * math.sqrt(T)
    ) / 100

    # ======================================
    # RHO (PER 1% RATE CHANGE)
    # ======================================

    call_rho = (
        K * T * math.exp(-r * T) * normal_cdf(d2)
    ) / 100

    put_rho = (
        -K * T * math.exp(-r * T) * normal_cdf(-d2)
    ) / 100

    # Return all results

    return {
        "call_delta": call_delta,
        "put_delta": put_delta,
        "gamma": gamma,
        "call_theta_daily": call_theta,
        "put_theta_daily": put_theta,
        "vega_per_1pct": vega,
        "call_rho_per_1pct": call_rho,
        "put_rho_per_1pct": put_rho
    }