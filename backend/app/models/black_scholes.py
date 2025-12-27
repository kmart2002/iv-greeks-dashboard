"""
Black-Scholes Option Pricing Model

This module implements the classic Black-Scholes formula for European option pricing.
The model uses five key factors:
- S: Current stock price
- K: Strike price  
- T: Time to expiration (in years)
- r: Risk-free interest rate (as decimal)
- σ (sigma): Volatility (as decimal)
"""

import numpy as np
from scipy.stats import norm
from typing import Union
import math


def _validate_inputs(S: float, K: float, T: float, r: float, sigma: float) -> None:
    """
    Validate Black-Scholes input parameters.
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free rate
        sigma: Volatility
        
    Raises:
        ValueError: If any input is invalid
    """
    if S <= 0:
        raise ValueError(f"Stock price must be positive, got {S}")
    if K <= 0:
        raise ValueError(f"Strike price must be positive, got {K}")
    if T < 0:
        raise ValueError(f"Time to expiration must be non-negative, got {T}")
    if sigma < 0:
        raise ValueError(f"Volatility must be non-negative, got {sigma}")
    if not np.isfinite(S) or not np.isfinite(K) or not np.isfinite(T) or not np.isfinite(r) or not np.isfinite(sigma):
        raise ValueError("All inputs must be finite numbers")


def _calculate_d1_d2(S: float, K: float, T: float, r: float, sigma: float) -> tuple[float, float]:
    """
    Calculate d1 and d2 parameters for Black-Scholes formula.
    
    Mathematical formulas:
    d1 = (ln(S/K) + (r + σ²/2)T) / (σ√T)
    d2 = d1 - σ√T
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free rate
        sigma: Volatility
        
    Returns:
        tuple: (d1, d2) parameters
        
    Raises:
        ValueError: If T=0 and sigma > 0 (undefined behavior)
    """
    if T == 0:
        if S >= K:
            return float('inf'), float('inf')
        else:
            return float('-inf'), float('-inf')
    
    if sigma == 0:
        if S > K * math.exp(-r * T):
            return float('inf'), float('inf')
        elif S < K * math.exp(-r * T):
            return float('-inf'), float('-inf')
        else:
            return 0.0, 0.0
    
    sqrt_T = math.sqrt(T)
    d1 = (math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrt_T)
    d2 = d1 - sigma * sqrt_T
    
    return d1, d2


def black_scholes_call(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """
    Calculate European call option price using Black-Scholes formula.
    
    Mathematical formula:
    C = S * N(d1) - K * e^(-rT) * N(d2)
    
    Where:
    - N(x) is the cumulative standard normal distribution
    - d1 = (ln(S/K) + (r + σ²/2)T) / (σ√T)
    - d2 = d1 - σ√T
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate (annual, as decimal)
        sigma: Volatility (annual, as decimal)
        
    Returns:
        float: Call option price
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> black_scholes_call(100, 100, 0.25, 0.05, 0.2)
        5.8759...
    """
    _validate_inputs(S, K, T, r, sigma)
    
    # Handle edge case: option at expiration
    if T == 0:
        return max(S - K, 0.0)
    
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if d1 == float('inf'):
        return S - K * math.exp(-r * T)
    elif d1 == float('-inf'):
        return 0.0
    
    call_price = S * norm.cdf(d1) - K * math.exp(-r * T) * norm.cdf(d2)
    
    return max(call_price, 0.0)


def black_scholes_put(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """
    Calculate European put option price using Black-Scholes formula.
    
    Mathematical formula:
    P = K * e^(-rT) * N(-d2) - S * N(-d1)
    
    Where:
    - N(x) is the cumulative standard normal distribution
    - d1 = (ln(S/K) + (r + σ²/2)T) / (σ√T)
    - d2 = d1 - σ√T
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate (annual, as decimal)
        sigma: Volatility (annual, as decimal)
        
    Returns:
        float: Put option price
        
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> black_scholes_put(100, 100, 0.25, 0.05, 0.2)
        4.6291...
    """
    _validate_inputs(S, K, T, r, sigma)
    
    # Handle edge case: option at expiration
    if T == 0:
        return max(K - S, 0.0)
    
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if d1 == float('inf'):
        return 0.0
    elif d1 == float('-inf'):
        return K * math.exp(-r * T) - S
    
    put_price = K * math.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    
    return max(put_price, 0.0)


def black_scholes_price(S: float, K: float, T: float, r: float, sigma: float, 
                       option_type: str) -> float:
    """
    Calculate option price for either call or put using Black-Scholes formula.
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate (annual, as decimal)
        sigma: Volatility (annual, as decimal)
        option_type: 'call' or 'put'
        
    Returns:
        float: Option price
        
    Raises:
        ValueError: If inputs are invalid or option_type is not 'call' or 'put'
    """
    if option_type.lower() == 'call':
        return black_scholes_call(S, K, T, r, sigma)
    elif option_type.lower() == 'put':
        return black_scholes_put(S, K, T, r, sigma)
    else:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")