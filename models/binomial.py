import math


# ==========================================
# BINOMIAL TREE OPTION PRICING
# ==========================================

def binomial_price(
    S, K, T, r, sigma, q, steps, option_type, american=False
):

    option_type = option_type.lower()

    if option_type not in ["call", "put"]:
        raise ValueError("Option type must be Call or Put.")

    if S <= 0 or K <= 0:
        raise ValueError("Stock and strike prices must be positive.")

    if T < 0:
        raise ValueError("Time cannot be negative.")

    if T == 0:
        if option_type == "call":
            return max(S - K, 0)
        else:
            return max(K - S, 0)

    if sigma <= 0:
        raise ValueError("Volatility must be positive.")

    if steps <= 0:
        raise ValueError("Number of steps must be positive.")

    # ======================================
    # 1. CALCULATE UP AND DOWN FACTORS
    # ======================================

    dt = T / steps

    u = math.exp(sigma * math.sqrt(dt))
    d = 1 / u

    # Risk-neutral probability

    p = (math.exp((r - q) * dt) - d) / (u - d)

    if p < 0 or p > 1:
        raise ValueError(
            "Invalid probability. Try increasing the number of steps."
        )

    # Discount factor

    discount = math.exp(-r * dt)

    # ======================================
    # 2. CALCULATE PAYOFFS AT EXPIRY
    # ======================================

    option_values = []

    for up_moves in range(steps + 1):

        down_moves = steps - up_moves

        final_stock = (
            S * (u ** up_moves) * (d ** down_moves)
        )

        if option_type == "call":
            payoff = max(final_stock - K, 0)

        else:
            payoff = max(K - final_stock, 0)

        option_values.append(payoff)

    # ======================================
    # 3. WORK BACKWARDS THROUGH THE TREE
    # ======================================

    for step in range(steps - 1, -1, -1):

        new_values = []

        for up_moves in range(step + 1):

            # Value of continuing to hold the option

            continuation = discount * (
                p * option_values[up_moves + 1]
                + (1 - p) * option_values[up_moves]
            )

            if american:

                down_moves = step - up_moves

                current_stock = (
                    S * (u ** up_moves) * (d ** down_moves)
                )

                if option_type == "call":
                    exercise_now = max(current_stock - K, 0)

                else:
                    exercise_now = max(K - current_stock, 0)

                # Choose the better option

                value = max(exercise_now, continuation)

            else:

                # European options cannot be exercised early

                value = continuation

            new_values.append(value)

        option_values = new_values

    # ======================================
    # 4. RETURN TODAY'S OPTION PRICE
    # ======================================

    return option_values[0]