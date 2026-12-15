
# Black-Scholes Options Analyser

An interactive options pricing and quantitative finance application built using **Python and Streamlit**. The project combines analytical pricing, numerical methods, Monte Carlo simulation and interactive visualisations in a single dashboard.

## Features

| Module | Functionality |
|---|---|
| **Option Pricing** | European Call and Put pricing using Black-Scholes |
| **Option Greeks** | Calculation of Delta, Gamma, Theta, Vega and Rho |
| **Implied Volatility** | Numerical calculation using the Bisection Method |
| **Visualisations** | Six interactive graphs covering option prices, payoffs and Greeks |
| **Binomial Tree** | European and American option pricing using the CRR model |
| **Monte Carlo** | European option pricing through risk-neutral simulation |
| **Model Comparison** | Comparison of Black-Scholes, Binomial and Monte Carlo results |

### Interactive Visualisations

The dashboard includes:

1. Option Price vs Stock Price
2. Option Price vs Volatility
3. Option Price vs Time to Expiry
4. Option Payoff and Profit Diagrams
5. Greeks vs Stock Price
6. Call and Put Price Heatmaps

---

## Dashboard Preview

### Option Pricing

![Option Pricing Dashboard](screenshots/option-pricing.png)

### Option Greeks

![Greeks Dashboard](screenshots/greeks.png)

### Model Comparison

![Model Comparison Dashboard](screenshots/model-comparison.png)

---


## Mathematical Methodology

### 1. Black-Scholes Model

The intermediate variables are:

$$
d_1 =
\frac{\ln(S/K)+(r-q+\frac{1}{2}\sigma^2)T}
{\sigma\sqrt{T}}
$$

$$
d_2=d_1-\sigma\sqrt{T}
$$

European Call and Put prices:

$$
C=Se^{-qT}N(d_1)-Ke^{-rT}N(d_2)
$$

$$
P=Ke^{-rT}N(-d_2)-Se^{-qT}N(-d_1)
$$

Here, $N(x)$ denotes the cumulative standard normal distribution function.

### 2. Option Greeks

The application calculates the five principal sensitivities:

- **Delta:** Sensitivity to the underlying stock price.
- **Gamma:** Rate of change of Delta.
- **Theta:** Sensitivity to the passage of time.
- **Vega:** Sensitivity to volatility.
- **Rho:** Sensitivity to the risk-free interest rate.

Theta is displayed per day, while Vega and Rho are displayed per one percentage-point change.

### 3. Implied Volatility

Implied volatility is obtained using the Bisection Method by solving:

$$
V_{BS}(\sigma_{IV})=V_{\text{market}}
$$

The algorithm iteratively narrows the volatility interval until the theoretical price sufficiently matches the observed option premium.

### 4. Binomial Tree Model

The Cox-Ross-Rubinstein (CRR) model uses:

$$
u=e^{\sigma\sqrt{\Delta t}},
\qquad d=\frac{1}{u}
$$

The risk-neutral probability is:

$$
p=\frac{e^{(r-q)\Delta t}-d}{u-d}
$$

Option values are calculated through backward induction. American options additionally account for early exercise by comparing immediate exercise value with continuation value.

### 5. Monte Carlo Simulation

Terminal stock prices are simulated using risk-neutral Geometric Brownian Motion:

$$
S_T=S_0\exp\left[
(r-q-\frac{\sigma^2}{2})T
+\sigma\sqrt{T}Z
\right]
$$

where:

$$
Z\sim N(0,1)
$$

The estimated option price is the average discounted payoff:

$$
\hat V_0=
e^{-rT}\frac{1}{M}
\sum_{i=1}^{M}\text{Payoff}(S_T^{(i)})
$$

The standard error and approximate 95% confidence interval are:

$$
SE=\frac{s}{\sqrt{M}}
$$

$$
\text{95\% CI}\approx\hat V_0\pm1.96SE
$$

### 6. Model Comparison

Black-Scholes is used as the European-option analytical benchmark.

The application compares the numerical methods using:


```math
\text{Absolute Difference}
=
\left|V_{\text{Numerical}}-V_{\text{BS}}\right|
```

It also reports Monte Carlo uncertainty and approximate computation times.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive dashboard |
| NumPy | Numerical calculations and simulations |
| Matplotlib | Graphs and visualisations |
| Git & GitHub | Version control and project hosting |

## Project Structure


```text
Black_Scholes_Model/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
├── .gitattributes
│
├── models/
│   ├── __init__.py
│   ├── black_scholes.py
│   ├── greeks.py
│   ├── implied_volatility.py
│   ├── binomial.py
│   └── monte_carlo.py
│
├── visualisations/
│   ├── __init__.py
│   └── graphs.py
│
├── graphs/
│   ├── 1_price_vs_stock.png
│   ├── 2_price_vs_volatility.png
│   ├── 3_price_vs_expiry.png
│   ├── 4_payoff_and_profit.png
│   ├── 5_greeks_vs_stock.png
│   └── 6_price_heatmaps.png
│
└── practice/
    ├── 1_Options_Pricing_Calculator.py
    ├── 2_Options_Greeks.py
    ├── 3_Implied_Volatility.py
    ├── 4_Graphs.py
    ├── 5_Binomial_Monte_Carlo.py
    ├── 6_Streamlit_Basics.py
    ├── 7_Streamlit_Black_Scholes.py
    ├── 8_Streamlit_Greeks.py
    ├── 9_Streamlit_Implied_Volatility.py
    ├── 10_Streamlit_Graphs.py
    └── 11_Streamlit_Model_Comparison.py
```


The project follows a modular structure. Mathematical calculations, visualisations and the main application interface are maintained separately.

## Installation and Usage

**1. Clone the repository**

```bash
git clone https://github.com/atharv28-codes/Black_Scholes_Model.git
cd Black_Scholes_Model
```

**2. Install dependencies**

```bash
python -m pip install -r requirements.txt
```

**3. Launch the application**

```bash
python -m streamlit run app.py
```

The dashboard will open in your web browser.

## Default Parameters

The application initially uses:

| Parameter | Default Value |
|---|---:|
| Stock Price | 100 |
| Strike Price | 100 |
| Days to Expiry | 365 |
| Risk-free Rate | 5% |
| Volatility | 20% |
| Dividend Yield | 0% |

All market parameters can be modified through the dashboard. Binomial steps and Monte Carlo simulation counts can also be adjusted.

## Assumptions and Limitations

- Black-Scholes assumes constant volatility and interest rates, continuous trading and a lognormal stock-price process.
- Black-Scholes is used for European options; American options are handled using the Binomial Tree.
- Binomial accuracy depends on the number of time steps.
- Monte Carlo estimates contain sampling uncertainty, which generally decreases as the simulation count increases.
- Monte Carlo uses terminal-price simulation for European options; American Monte Carlo pricing is not implemented.
- The random seed is fixed internally for reproducibility.
- Market parameters and option premiums are entered manually. Live market data is not integrated.
- Numerical differences relative to Black-Scholes measure agreement with the theoretical benchmark, not actual market pricing error.
- Transaction costs, brokerage charges and taxes are not included.

## Disclaimer

This project is developed for educational and quantitative finance learning purposes. All calculated prices are theoretical model estimates and may differ from actual market prices. Nothing in this project constitutes investment advice.
