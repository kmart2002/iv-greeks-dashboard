# Options Greeks: Mathematical Foundation and Practical Usage

## 📊 Overview

This document explains the mathematical calculations behind the Options Greeks in our dashboard, what each Greek represents, and how to effectively use the analytics tools for options trading decisions.

---

## 🧮 Mathematical Formulations

### **Black-Scholes Foundation**

All Greeks are derived from the Black-Scholes option pricing formula:

**Call Option Price:**
```
C = S₀ × N(d₁) - K × e^(-rT) × N(d₂)
```

**Put Option Price:**
```
P = K × e^(-rT) × N(-d₂) - S₀ × N(-d₁)
```

Where:
- `S₀` = Current stock price
- `K` = Strike price
- `T` = Time to expiration (in years)
- `r` = Risk-free interest rate
- `σ` = Volatility (annual)
- `N(x)` = Cumulative standard normal distribution

**d₁ and d₂ calculations:**
```
d₁ = [ln(S₀/K) + (r + σ²/2)T] / (σ√T)
d₂ = d₁ - σ√T
```

---

## 📈 The Greeks: Detailed Analysis

### **1. Delta (Δ) - Price Sensitivity**

**Mathematical Definition:**
```
Δ_call = ∂C/∂S = N(d₁)
Δ_put = ∂P/∂S = N(d₁) - 1 = -N(-d₁)
```

**Implementation in Code:**
```python
def calculate_delta(S: float, K: float, T: float, r: float, sigma: float, option_type: str) -> float:
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    if option_type.lower() == 'call':
        return norm.cdf(d1)
    else:  # put
        return norm.cdf(d1) - 1.0
```

**What Delta Tells You:**
- **Range**: Call [0, 1], Put [-1, 0]
- **Interpretation**: For every $1 move in the stock, the option price changes by Delta dollars
- **Hedge Ratio**: Number of shares needed to hedge one option contract
- **Probability**: Approximate probability the option finishes in-the-money

**Trading Applications:**
- **Delta Neutral**: Δ = 0 (neutral to small price moves)
- **High Delta (0.7-1.0)**: Behaves like the stock, good for directional plays
- **Low Delta (0.0-0.3)**: Cheaper exposure, higher leverage, lower probability

---

### **2. Gamma (Γ) - Convexity**

**Mathematical Definition:**
```
Γ = ∂²C/∂S² = ∂Δ/∂S = φ(d₁) / (S × σ × √T)
```

Where `φ(x)` is the standard normal probability density function.

**Implementation in Code:**
```python
def calculate_gamma(S: float, K: float, T: float, r: float, sigma: float) -> float:
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Standard normal PDF of d1
    phi_d1 = (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * d1 * d1)
    
    return phi_d1 / (S * sigma * math.sqrt(T))
```

**What Gamma Tells You:**
- **Range**: Always positive [0, ∞)
- **Interpretation**: How much Delta changes for a $1 move in the stock
- **Convexity**: Measures the "curve" in the option's price response
- **Maximum**: Highest for ATM options near expiration

**Trading Applications:**
- **Long Gamma**: Profit from large moves in either direction
- **Short Gamma**: Profit from stock staying in a range
- **Gamma Scalping**: Trading the stock to capture gamma profits

---

### **3. Theta (Θ) - Time Decay**

**Mathematical Definition:**
```
Θ_call = ∂C/∂T = -[S₀φ(d₁)σ / (2√T) + rKe^(-rT)N(d₂)]
Θ_put = ∂P/∂T = -[S₀φ(d₁)σ / (2√T) - rKe^(-rT)N(-d₂)]
```

**Implementation in Code:**
```python
def calculate_theta(S: float, K: float, T: float, r: float, sigma: float, option_type: str) -> float:
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Standard normal PDF of d1
    phi_d1 = (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * d1 * d1)
    
    # Common term
    term1 = -(S * phi_d1 * sigma) / (2.0 * math.sqrt(T))
    
    if option_type.lower() == 'call':
        term2 = -r * K * math.exp(-r * T) * norm.cdf(d2)
        theta_annual = term1 + term2
    else:  # put
        term2 = r * K * math.exp(-r * T) * norm.cdf(-d2)
        theta_annual = term1 + term2
    
    return theta_annual / 365.0  # Convert to daily decay
```

**What Theta Tells You:**
- **Range**: Usually negative for long positions
- **Interpretation**: Daily time decay in option value
- **Acceleration**: Increases as expiration approaches
- **Maximum Impact**: ATM options near expiration

**Trading Applications:**
- **Theta Positive**: Benefit from time passage (short options)
- **Theta Negative**: Hurt by time passage (long options)
- **Time Management**: Critical for short-term trades

---

### **4. Vega (ν) - Volatility Sensitivity**

**Mathematical Definition:**
```
ν = ∂C/∂σ = S₀ × √T × φ(d₁)
```

**Implementation in Code:**
```python
def calculate_vega(S: float, K: float, T: float, r: float, sigma: float) -> float:
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Standard normal PDF of d1
    phi_d1 = (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * d1 * d1)
    
    vega_percent = S * math.sqrt(T) * phi_d1
    
    return vega_percent / 100.0  # Convert to 1% change basis
```

**What Vega Tells You:**
- **Range**: Always positive [0, ∞)
- **Interpretation**: Price change for 1% increase in volatility
- **Maximum**: Highest for ATM options with more time
- **Volatility Risk**: Exposure to implied volatility changes

**Trading Applications:**
- **Long Vega**: Benefit from volatility increases
- **Short Vega**: Benefit from volatility decreases
- **Volatility Trading**: Core to volatility-based strategies

---

### **5. Rho (ρ) - Interest Rate Sensitivity**

**Mathematical Definition:**
```
ρ_call = ∂C/∂r = K × T × e^(-rT) × N(d₂)
ρ_put = ∂P/∂r = -K × T × e^(-rT) × N(-d₂)
```

**Implementation in Code:**
```python
def calculate_rho(S: float, K: float, T: float, r: float, sigma: float, option_type: str) -> float:
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    if option_type.lower() == 'call':
        rho_percent = K * T * math.exp(-r * T) * norm.cdf(d2)
    else:  # put
        rho_percent = -K * T * math.exp(-r * T) * norm.cdf(-d2)
    
    return rho_percent / 100.0  # Convert to 1% change basis
```

**What Rho Tells You:**
- **Range**: Call [0, ∞), Put (-∞, 0]
- **Interpretation**: Price change for 1% interest rate change
- **Importance**: More significant for longer-term options
- **Direction**: Calls benefit from rate increases, puts suffer

**Trading Applications:**
- **Rate Environment**: Consider when rates are volatile
- **Long-Term Options**: More sensitive to rate changes
- **LEAPS Trading**: Important for long-dated options

---

## 🔧 Tool Usage Guide

### **1. Option Pricing Calculator**

**Purpose**: Real-time Black-Scholes pricing with live Greeks

**How to Use:**
1. **Set Parameters**:
   - Stock Price (S): Current market price
   - Strike Price (K): Option's exercise price
   - Time (T): Years to expiration (0.25 = 3 months)
   - Rate (r): Risk-free rate (typically 3-5%)
   - Volatility (σ): Expected annual volatility (15-50%)
   - Type: Call or Put

2. **Interpret Results**:
   - **Option Price**: Fair value based on Black-Scholes
   - **Greeks**: Risk sensitivities
   - **Moneyness**: ITM/ATM/OTM classification

**Example Scenarios**:
```
Scenario 1 - Tech Stock Call:
S=$150, K=$155, T=0.08 (30 days), r=4%, σ=35%
→ Moderately OTM, high volatility, short-term

Scenario 2 - Index Put Hedge:
S=$4200, K=$4000, T=0.25 (3 months), r=4%, σ=18%
→ OTM protective put, moderate volatility
```

---

### **2. Greeks Visualization Dashboard**

**Purpose**: Interactive analysis of Greeks across different market scenarios

**How to Use:**

**Parameter Sensitivity Analysis**:
1. **Delta vs Spot**: See how directional exposure changes
   - Flat curve = Low delta, insensitive to moves
   - Steep curve = High delta, stock-like behavior

2. **Gamma vs Spot**: Understand convexity
   - Peak at ATM = Maximum convexity
   - Low at ITM/OTM = Linear behavior

3. **Theta vs Time**: Time decay acceleration
   - Steep near expiration = Fast decay
   - Flat far out = Slow decay

4. **Vega vs Volatility**: Volatility sensitivity
   - Higher for ATM options
   - Lower for deep ITM/OTM

**Trading Applications**:
- **Strategy Selection**: Compare Greeks profiles
- **Risk Assessment**: Identify primary risk factors
- **Hedging**: Design offsetting positions

---

### **3. Implied Volatility Calculator**

**Purpose**: Extract market's volatility expectations from option prices

**How to Use:**
1. **Input Market Data**:
   - Market Option Price: Current bid/ask or last trade
   - Underlying Parameters: S, K, T, r
   - Option Type: Call or Put

2. **Analyze Results**:
   - **Implied Volatility**: Market's expectation
   - **Historical Percentile**: Relative to past volatility
   - **Trading Signal**: Buy/sell recommendation

**Interpretation**:
- **High IV**: Options expensive, consider selling
- **Low IV**: Options cheap, consider buying
- **IV Rank**: Compare to historical range

**Example**:
```
Market Price: $5.20 for AAPL 155 Call (30 days)
Stock: $150, Risk-free: 4%
→ Implied Vol: 28%
→ If historical range is 20-35%, this is moderate
```

---

### **4. Option Chain Analysis**

**Purpose**: Comprehensive analysis across multiple strikes

**How to Use:**
1. **Set Base Parameters**: Stock price, time, rate, volatility
2. **Review Chain**: All strikes with calls and puts
3. **Filter Options**: By moneyness or other criteria
4. **Export Data**: CSV for further analysis

**Analysis Techniques**:
- **Skew Analysis**: Compare IV across strikes
- **Put/Call Ratio**: Market sentiment indicator
- **Volume Distribution**: Liquidity patterns
- **Greeks Laddering**: Risk across strikes

**Key Metrics**:
- **Total Volume**: Market activity
- **Put/Call Ratio**: Bearish/bullish sentiment
- **Moneyness Distribution**: Strike selection patterns

---

## 📊 Practical Trading Examples

### **Example 1: Earnings Play**

**Setup**: 
- Stock at $100, earnings in 2 weeks (T=0.038)
- Expecting 5% move, historical vol 25%, current IV 45%

**Analysis**:
- High IV suggests expensive options
- Short straddle might profit from IV crush
- Greeks: High Theta, negative Vega exposure

### **Example 2: Protective Put**

**Setup**:
- Long 1000 shares at $100
- Buy $95 puts, 3 months out (T=0.25)

**Analysis**:
- Delta ≈ -0.25, so 250 share equivalent hedge
- Costs Theta daily, but provides downside protection
- Adjust strike based on risk tolerance

### **Example 3: Iron Condor**

**Setup**:
- Sell $95-$105 straddle, Buy $90-$110 strangle
- Profit zone: $95-$105

**Greeks Analysis**:
- Delta neutral (≈0)
- Positive Theta (time decay helps)
- Negative Gamma (hurt by large moves)
- Short Vega (benefits from IV decrease)

---

## ⚠️ Important Considerations

### **Model Limitations**
1. **Assumptions**: Constant volatility, European exercise, no dividends
2. **Real Market**: Transaction costs, bid-ask spreads, liquidity
3. **Early Exercise**: American options not accounted for

### **Risk Management**
1. **Position Sizing**: Never risk more than you can afford
2. **Greeks Monitoring**: Track exposures continuously
3. **Scenario Analysis**: Test under different market conditions
4. **Exit Strategy**: Define profit targets and stop losses

### **Market Conditions**
1. **Volatility Regime**: High/low volatility environments
2. **Interest Rates**: Consider current rate environment
3. **Market Events**: Earnings, Fed meetings, economic data
4. **Liquidity**: Ensure adequate option volume

---

## 🚀 Advanced Usage Tips

### **Portfolio Construction**
1. **Delta Hedging**: Maintain delta neutral exposure
2. **Gamma Scalping**: Trade underlying to capture gamma
3. **Theta Harvesting**: Collect time decay systematically
4. **Volatility Trading**: Buy low IV, sell high IV

### **Risk Monitoring**
1. **Daily Greeks**: Monitor exposures
2. **Scenario Testing**: Stress test positions
3. **Correlation Risk**: Consider underlying correlations
4. **Liquidity Risk**: Ensure exit capability

### **Performance Analysis**
1. **P&L Attribution**: Identify profit sources
2. **Greeks Sensitivity**: Understand risk drivers
3. **Strategy Effectiveness**: Measure against objectives
4. **Market Timing**: Evaluate entry/exit timing

---

*This documentation provides the mathematical foundation and practical guidance for using the Options Analytics Dashboard effectively. The calculations are based on standard Black-Scholes methodology with industry-standard implementations.*