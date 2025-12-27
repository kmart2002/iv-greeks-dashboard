# Options Analytics Dashboard - User Guide

## 🎯 Quick Start Guide

### **Getting Started**
1. **Frontend**: Open http://localhost:5173/ in your browser
2. **API Documentation**: Visit http://localhost:8000/docs for API reference
3. **Navigation**: Use the tab navigation to switch between tools

### **Dashboard Overview**
The dashboard provides four main analytical tools:
- **Option Pricing Calculator** - Real-time Black-Scholes pricing
- **Greeks Analysis** - Interactive sensitivity visualizations
- **Implied Volatility** - Market volatility extraction
- **Option Chain** - Multi-strike analysis table

---

## 📱 Interface Guide

### **Main Navigation**
- **Desktop**: Top navigation bar with tool icons and names
- **Mobile**: Hamburger menu with expanded descriptions
- **Active Tab**: Highlighted in blue with distinctive styling

### **Common Interface Elements**
- **Parameter Controls**: Consistent input fields across all tools
- **Real-time Updates**: 500ms debounced calculations
- **Loading States**: Spinners during API calls
- **Error Handling**: Clear error messages with suggestions

---

## 🔧 Tool-by-Tool Usage

### **1. Option Pricing Calculator**

**Purpose**: Calculate fair value and Greeks for a single option

**Input Parameters**:
- **Stock Price (S)**: Current market price of the underlying
- **Strike Price (K)**: Exercise price of the option
- **Time to Expiration**: Years (0.25 = 3 months, 0.02 ≈ 1 week)
- **Risk-free Rate**: Annual rate (typically 3-5%)
- **Volatility (σ)**: Expected annual volatility (15-50% typical range)
- **Option Type**: Call or Put selection

**Output Display**:
- **Option Price**: Theoretical fair value
- **Moneyness Badge**: ITM (green), ATM (gray), OTM (red)
- **Greeks Panel**: All five Greeks with color coding
- **Quick Interpretation**: Plain English explanations

**Practical Examples**:
```
Conservative Trade:
S=$100, K=$105, T=0.25, r=4%, σ=20%, Call
→ Slightly OTM call with low volatility

Aggressive Trade:
S=$100, K=$95, T=0.08, r=4%, σ=45%, Put
→ ITM put with high volatility, short timeframe
```

**Tips**:
- Watch how Greeks change as you adjust parameters
- ITM options have higher Delta (more stock-like)
- ATM options have highest Gamma and Vega
- Shorter timeframes increase Theta impact

---

### **2. Greeks Visualization Dashboard**

**Purpose**: Interactive analysis of how Greeks change across different scenarios

**Parameter Controls**: 
- Streamlined controls at the top
- Changes immediately update all charts
- Default values provide good starting analysis

**Chart Types**:

**Delta vs Spot Price**:
- **X-axis**: Stock price range (±30% around current)
- **Y-axis**: Delta value
- **Insight**: See directional exposure across price levels
- **Shape**: S-curve for calls, inverted S for puts

**Gamma vs Spot Price**:
- **X-axis**: Stock price range
- **Y-axis**: Gamma value (always positive)
- **Insight**: Convexity measurement
- **Peak**: Maximum at ATM (around current stock price)

**Theta vs Time to Expiration**:
- **X-axis**: Days to expiration
- **Y-axis**: Daily time decay
- **Insight**: How time decay accelerates
- **Pattern**: Exponential increase near expiration

**Vega vs Volatility**:
- **X-axis**: Volatility levels (10% to 60%)
- **Y-axis**: Volatility sensitivity
- **Insight**: How sensitive option is to vol changes
- **Pattern**: Generally decreasing with higher volatility

**Greeks Summary Panel**:
- Current values for all Greeks
- Color-coded by typical interpretation
- Updates in real-time with parameter changes

**Trading Applications**:
- **Strategy Comparison**: See how different strikes behave
- **Risk Visualization**: Identify primary risk factors
- **Scenario Planning**: Model different market conditions

---

### **3. Implied Volatility Calculator**

**Purpose**: Extract the market's volatility expectations from current option prices

**Input Requirements**:
- **Market Option Price**: Current market price (bid/ask/last)
- **Standard Parameters**: S, K, T, r as before
- **Option Type**: Call or Put

**Advanced Features**:
- **Convergence Display**: Shows which method was used
- **Market Context**: Historical volatility comparison
- **Trading Signal**: Buy/sell recommendations
- **Value Breakdown**: Intrinsic vs time value

**Output Analysis**:

**Implied Volatility Result**:
- Main result with method used (Newton-Raphson/Bisection)
- Convergence indicator (green checkmark or red warning)
- Annual percentage display

**Option Breakdown**:
- Market Price vs Fair Value comparison
- Intrinsic Value calculation
- Time Value (Market Price - Intrinsic)

**Market Context Panel**:
- Historical percentile ranking
- Volatility rating (Low/Normal/High/Extreme)
- Trading recommendation based on IV level
- Historical range visualization

**Practical Usage**:
```
Example Analysis:
Market Price: $3.50 for AAPL $150 Call (30 days)
Current Stock: $148
→ IV: 28.5% (65th percentile)
→ Signal: "Above average volatility - exercise caution"
```

**Interpretation Guide**:
- **High IV Percentile (>80%)**: Options expensive, consider selling
- **Low IV Percentile (<20%)**: Options cheap, consider buying
- **Convergence Failed**: Option may be mispriced or have liquidity issues

---

### **4. Option Chain Analysis**

**Purpose**: Comprehensive analysis across multiple strikes simultaneously

**Interface Elements**:

**Parameter Controls**:
- **Auto-Generated Strikes**: Creates 21 strikes around current price
- **Interval Adjustment**: Modify strike spacing
- **Filter Options**: ITM/ATM/OTM filtering
- **Sort Functionality**: Click column headers to sort

**Summary Statistics**:
- **Total Strikes**: Number of strikes analyzed
- **Call/Put Volume**: Aggregate theoretical values
- **Put/Call Ratio**: Market sentiment indicator
- **Days to Expiration**: Time remaining

**Main Data Table**:
- **Strike Column**: Exercise prices with ATM highlighting
- **Calls Section**: Price and all Greeks for calls
- **Puts Section**: Price and all Greeks for puts
- **Moneyness Tags**: Visual ITM/ATM/OTM indicators

**Advanced Features**:
- **CSV Export**: Download data for external analysis
- **Real-time Updates**: Live calculations as parameters change
- **Mobile Responsive**: Horizontal scrolling on small screens

**Analysis Techniques**:

**Volatility Skew Analysis**:
```
Compare implied volatilities across strikes:
- OTM puts usually have higher IV (volatility skew)
- ATM options typically have mid-range IV
- Deep ITM may have lower IV
```

**Greeks Patterns**:
```
Delta patterns:
- Calls: Increase from OTM (0.1) to ITM (0.9)
- Puts: Decrease from OTM (-0.1) to ITM (-0.9)

Gamma patterns:
- Peak at ATM for both calls and puts
- Decrease for deep ITM/OTM options
```

**Risk Assessment**:
- **Portfolio Construction**: Select complementary strikes
- **Hedge Ratio Analysis**: Calculate hedge requirements
- **Liquidity Assessment**: Compare theoretical vs market volumes

---

## 🎯 Trading Workflow Examples

### **Workflow 1: Earnings Play Analysis**

**Step 1**: Check current IV in Implied Volatility Calculator
```
Input market price of ATM straddle
→ If IV > 40% and historical average is 25%
→ Options are expensive (potential short strategy)
```

**Step 2**: Analyze Greeks in Visualization Dashboard
```
Check Vega exposure across strikes
→ ATM options have highest Vega
→ Consider selling ATM, buying wings (iron condor)
```

**Step 3**: Build position in Option Chain Analysis
```
Compare different strike combinations
→ Export data to analyze profit zones
→ Select strikes with favorable Greeks profile
```

### **Workflow 2: Protective Hedging**

**Step 1**: Start with Option Pricing Calculator
```
Input current portfolio value as "stock price"
Choose hedge ratio (5-15% typical for protective puts)
→ Test different strikes and timeframes
```

**Step 2**: Visualize time decay impact
```
Use Greeks Dashboard to see Theta across time
→ Longer timeframes = lower daily cost
→ Balance protection time vs cost
```

**Step 3**: Compare hedge options in Option Chain
```
Analyze put strikes 5-15% OTM
→ Compare cost vs protection level
→ Consider different expirations
```

### **Workflow 3: Volatility Trading**

**Step 1**: Market Assessment
```
Use IV Calculator on multiple options
→ Identify high/low IV opportunities
→ Compare to historical ranges
```

**Step 2**: Strategy Selection
```
Greeks Visualization for strategy comparison:
- Long volatility: Buy straddles (positive Vega)
- Short volatility: Sell strangles (negative Vega)
```

**Step 3**: Execution Planning
```
Option Chain Analysis for optimal strikes
→ Balance Greeks exposure
→ Consider liquidity factors
```

---

## ⚠️ Important Notes and Limitations

### **Model Limitations**
1. **European Exercise**: No early exercise modeling
2. **Constant Parameters**: Volatility and rates assumed constant
3. **No Dividends**: Dividend yield not incorporated
4. **Perfect Liquidity**: No bid-ask spreads considered

### **Real-World Adjustments**
1. **Transaction Costs**: Add commissions and spreads
2. **Liquidity**: Ensure sufficient option volume
3. **Assignment Risk**: Consider early assignment for ITM short options
4. **Market Hours**: Greeks change continuously during trading

### **Risk Management Reminders**
1. **Position Sizing**: Never risk more than you can afford to lose
2. **Diversification**: Don't concentrate all risk in one position
3. **Exit Strategy**: Define profit targets and stop losses before entry
4. **Greeks Monitoring**: Track exposures daily, especially near expiration

---

## 🚀 Advanced Tips and Tricks

### **Parameter Optimization**
1. **Volatility Estimation**: Use recent historical volatility as baseline
2. **Time Adjustment**: Account for weekends and holidays in time calculation
3. **Rate Selection**: Use appropriate risk-free rate (Treasury bills)
4. **Multiple Scenarios**: Test various volatility and price scenarios

### **Dashboard Efficiency**
1. **Bookmarks**: Save common parameter sets in browser bookmarks
2. **Multiple Tabs**: Open different tools simultaneously
3. **Screen Layout**: Use wide screens for better chart visibility
4. **Export Workflow**: Regular data exports for record keeping

### **Professional Usage**
1. **Documentation**: Keep trading journal with rationale
2. **Performance Tracking**: Regular P&L analysis against Greeks predictions
3. **Market Regime**: Adjust strategies for different market environments
4. **Continuous Learning**: Regular review of Greeks behavior vs actual results

---

## 🔧 Troubleshooting

### **Common Issues**

**"Cannot find export named" errors**:
- Refresh the browser page
- Check that both servers are running
- Clear browser cache if persistent

**Slow calculations**:
- Check internet connection
- Reduce number of strikes in Option Chain
- Ensure backend server is responsive

**Unexpected results**:
- Verify input parameters are realistic
- Check for decimal vs percentage errors (volatility)
- Ensure time to expiration is positive

**Mobile display issues**:
- Use landscape orientation for complex tables
- Zoom out for better overview
- Use desktop for detailed analysis

### **Best Practices**
1. **Regular Validation**: Compare results with other option calculators
2. **Sanity Checks**: Ensure Greeks behave as expected
3. **Market Verification**: Cross-check with real market prices when possible
4. **Documentation**: Keep notes on any unusual observations

---

*This user guide provides comprehensive instructions for effectively using the Options Analytics Dashboard. For technical details on the mathematical calculations, see GREEKS_DOCUMENTATION.md.*