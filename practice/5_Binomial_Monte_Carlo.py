import math
import time
import numpy as np


# =====================================================
# 1. INPUTS: change these values to try another example
# =====================================================

S = 100.0          # Current stock price
K = 100.0          # Strike price
DAYS = 365         # Days until expiry
r = 0.05           # Risk-free rate: 5% = 0.05
sigma = 0.20       # Volatility: 20% = 0.20
q = 0.00           # Dividend yield: 0% = 0.00

BINOMIAL_STEPS = 200
MONTE_CARLO_SIMULATIONS = 100_000
RANDOM_SEED = 42

T = DAYS / 365     # Convert days into years


# =====================================================
# 2. BLACK-SCHOLES: reference price for European options
# =====================================================

def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def black_scholes(S, K, T, r, sigma, q, option_type):
    d1 = (
        math.log(S / K) + (r - q + 0.5 * sigma**2) * T
    ) / (sigma * math.sqrt(T))

    d2 = d1 - sigma * math.sqrt(T)

    if option_type == "call":
        price = (
            S * math.exp(-q * T) * normal_cdf(d1)
            - K * math.exp(-r * T) * normal_cdf(d2)
        )
    else:
        price = (
            K * math.exp(-r * T) * normal_cdf(-d2)
            - S * math.exp(-q * T) * normal_cdf(-d1)
        )

    return price


# =====================================================
# 3. BINOMIAL TREE: European and American options
# =====================================================

def binomial_price(S, K, T, r, sigma, q, steps, option_type, american=False):

    dt = T / steps

    # Up and down multipliers (CRR model)
    u = math.exp(sigma * math.sqrt(dt))
    d = 1 / u

    # Risk-neutral probability of an up movement
    p = (math.exp((r - q) * dt) - d) / (u - d)

    if p < 0 or p > 1:
        raise ValueError("Invalid probability. Check inputs or increase steps.")

    discount = math.exp(-r * dt)

    # First calculate option payoffs at expiry
    option_values = []

    for up_moves in range(steps + 1):
        down_moves = steps - up_moves
        final_stock = S * (u ** up_moves) * (d ** down_moves)

        if option_type == "call":
            payoff = max(final_stock - K, 0)
        else:
            payoff = max(K - final_stock, 0)

        option_values.append(payoff)

    # Now work backwards, one time step at a time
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
                current_stock = S * (u ** up_moves) * (d ** down_moves)

                if option_type == "call":
                    exercise_now = max(current_stock - K, 0)
                else:
                    exercise_now = max(K - current_stock, 0)

                # American: choose exercise now or continue
                value = max(exercise_now, continuation)
            else:
                # European: exercise only at expiry
                value = continuation

            new_values.append(value)

        option_values = new_values

    # The first remaining value is today's option price
    return option_values[0]


# =====================================================
# 4. MONTE CARLO: estimate European option prices
# =====================================================

def monte_carlo_prices(S, K, T, r, sigma, q, simulations, seed):

    rng = np.random.default_rng(seed)

    # Generate random numbers from a standard normal distribution
    z = rng.standard_normal(simulations)

    # Simulate the stock price at expiry.
    # For a European option, only the expiry price is needed.
    final_prices = S * np.exp(
        (r - q - 0.5 * sigma**2) * T
        + sigma * math.sqrt(T) * z
    )

    # Calculate the payoff in every simulation
    call_payoffs = np.maximum(final_prices - K, 0)
    put_payoffs = np.maximum(K - final_prices, 0)

    # Discount future payoffs back to today's value
    discount = math.exp(-r * T)
    discounted_calls = discount * call_payoffs
    discounted_puts = discount * put_payoffs

    # Average discounted payoffs = estimated option prices
    call_price = np.mean(discounted_calls)
    put_price = np.mean(discounted_puts)

    # Standard error measures uncertainty in each estimated average
    call_se = np.std(discounted_calls, ddof=1) / math.sqrt(simulations)
    put_se = np.std(discounted_puts, ddof=1) / math.sqrt(simulations)

    # Approximate 95% confidence intervals
    call_low = call_price - 1.96 * call_se
    call_high = call_price + 1.96 * call_se
    put_low = put_price - 1.96 * put_se
    put_high = put_price + 1.96 * put_se

    return (
        call_price, put_price,
        call_se, put_se,
        call_low, call_high,
        put_low, put_high
    )


# =====================================================
# 5. MAIN: run all models and compare the results
# =====================================================

def main():

    if S <= 0 or K <= 0 or DAYS <= 0 or sigma <= 0:
        raise ValueError("Stock, strike, days and volatility must be positive.")

    print("\nOPTIONS PRICING: BINOMIAL TREE AND MONTE CARLO")
    print("------------------------------------------------")
    print(f"Stock price:       {S:.2f}")
    print(f"Strike price:      {K:.2f}")
    print(f"Days to expiry:    {DAYS}")
    print(f"Risk-free rate:    {r * 100:.2f}%")
    print(f"Volatility:        {sigma * 100:.2f}%")
    print(f"Dividend yield:    {q * 100:.2f}%")

    # A. Black-Scholes reference prices
    start = time.perf_counter()
    bs_call = black_scholes(S, K, T, r, sigma, q, "call")
    bs_put = black_scholes(S, K, T, r, sigma, q, "put")
    bs_time = time.perf_counter() - start

    print("\n1. BLACK-SCHOLES REFERENCE PRICES")
    print(f"Call: {bs_call:.6f}")
    print(f"Put:  {bs_put:.6f}")

    # B. Show how Binomial prices change as we add more steps
    print("\n2. BINOMIAL TREE CONVERGENCE")
    print("Steps      European Call      European Put")

    step_values = [5, 10, 25, 50, 100, 200, 400]

    for steps in step_values:
        call = binomial_price(S, K, T, r, sigma, q, steps, "call")
        put = binomial_price(S, K, T, r, sigma, q, steps, "put")
        print(f"{steps:<11}{call:<19.6f}{put:.6f}")

    # C. Time the European Binomial prices for a fair model comparison
    start = time.perf_counter()

    bin_call = binomial_price(
        S, K, T, r, sigma, q, BINOMIAL_STEPS, "call"
    )
    bin_put = binomial_price(
        S, K, T, r, sigma, q, BINOMIAL_STEPS, "put"
    )

    binomial_time = time.perf_counter() - start

    # Calculate American prices separately (these are an extra feature)
    american_call = binomial_price(
        S, K, T, r, sigma, q, BINOMIAL_STEPS, "call", american=True
    )
    american_put = binomial_price(
        S, K, T, r, sigma, q, BINOMIAL_STEPS, "put", american=True
    )

    print(f"\n3. BINOMIAL RESULTS ({BINOMIAL_STEPS} steps)")
    print(f"European Call: {bin_call:.6f}")
    print(f"European Put:  {bin_put:.6f}")
    print(f"American Call: {american_call:.6f}")
    print(f"American Put:  {american_put:.6f}")

    # D. Monte Carlo prices and their uncertainty
    start = time.perf_counter()

    mc = monte_carlo_prices(
        S, K, T, r, sigma, q,
        MONTE_CARLO_SIMULATIONS, RANDOM_SEED
    )

    monte_carlo_time = time.perf_counter() - start

    (mc_call, mc_put, call_se, put_se,
     call_low, call_high, put_low, put_high) = mc

    print(f"\n4. MONTE CARLO RESULTS ({MONTE_CARLO_SIMULATIONS:,} simulations)")
    print(f"Call estimate: {mc_call:.6f}")
    print(f"Call standard error: {call_se:.6f}")
    print(f"Call 95% confidence interval: [{call_low:.6f}, {call_high:.6f}]")

    print(f"\nPut estimate: {mc_put:.6f}")
    print(f"Put standard error: {put_se:.6f}")
    print(f"Put 95% confidence interval: [{put_low:.6f}, {put_high:.6f}]")

    # E. Show how Monte Carlo estimates settle as simulations increase
    print("\n5. MONTE CARLO CONVERGENCE (CALL)")
    print("Simulations       Estimated Call       Standard Error")

    simulation_values = [1_000, 5_000, 10_000, 50_000, 100_000]

    for number in simulation_values:
        result = monte_carlo_prices(
            S, K, T, r, sigma, q, number, RANDOM_SEED
        )
        print(f"{number:<18,}{result[0]:<21.6f}{result[2]:.6f}")

    # F. Compare all three methods for European options
    print("\n6. EUROPEAN PRICE COMPARISON")
    print("Model              Call Price       Put Price")
    print(f"Black-Scholes      {bs_call:<16.6f}{bs_put:.6f}")
    print(f"Binomial           {bin_call:<16.6f}{bin_put:.6f}")
    print(f"Monte Carlo        {mc_call:<16.6f}{mc_put:.6f}")

    # G. Compare numerical prices with Black-Scholes
    print("\n7. ABSOLUTE ERROR VS BLACK-SCHOLES")
    print(f"Binomial call error:    {abs(bin_call - bs_call):.6f}")
    print(f"Binomial put error:     {abs(bin_put - bs_put):.6f}")
    print(f"Monte Carlo call error: {abs(mc_call - bs_call):.6f}")
    print(f"Monte Carlo put error:  {abs(mc_put - bs_put):.6f}")

    # H. Rough timing comparison
    print("\n8. APPROXIMATE COMPUTATION TIMES")
    print(f"Black-Scholes: {bs_time:.6f} seconds")
    print(f"Binomial:      {binomial_time:.6f} seconds")
    print(f"Monte Carlo:   {monte_carlo_time:.6f} seconds")
    print("(Times depend on your computer and current workload.)")

    print("\nDone! European prices were compared across all three models.")
    print("The Binomial Tree also calculated American call and put prices.")


if __name__ == "__main__":
    main()