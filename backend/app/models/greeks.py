"""
Options Greeks Calculation Module

This module implements analytical formulas for all major option Greeks:
- Delta: Sensitivity to underlying price changes
- Gamma: Rate of change of delta
- Theta: Time decay (per day)
- Vega: Sensitivity to volatility changes (per 1% change)
- Rho: Sensitivity to interest rate changes (per 1% change)

All calculations use analytical Black-Scholes formulas for accuracy.
"""

import numpy as np
import math
from typing import Dict, Union, Optional
from scipy.stats import norm

from .black_scholes import _validate_inputs, _calculate_d1_d2


def norm_pdf(x: float) -> float:
    """
    Calculate standard normal probability density function.
    
    Mathematical formula:
    φ(x) = (1/√(2π)) * e^(-x²/2)
    
    Args:
        x: Input value
        
    Returns:
        float: Standard normal PDF at x
    """
    return norm.pdf(x)


def calculate_delta(S: float, K: float, T: float, r: float, sigma: float, 
                   option_type: str) -> float:
    """
    Calculate option delta (sensitivity to underlying price).
    
    Mathematical formulas:
    Call Delta = N(d1)
    Put Delta = N(d1) - 1 = -N(-d1)
    
    Where:
    d1 = (ln(S/K) + (r + σ²/2)T) / (σ√T)
    N(x) = cumulative standard normal distribution
    
    Delta ranges:
    - Call delta: [0, 1]
    - Put delta: [-1, 0]
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        option_type: 'call' or 'put'
        
    Returns:
        float: Option delta
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_inputs(S, K, T, r, sigma)
    
    if option_type.lower() not in ['call', 'put']:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")
    
    # Handle edge case: at expiration
    if T == 0:
        if option_type.lower() == 'call':
            return 1.0 if S > K else 0.0
        else:  # put
            return -1.0 if S < K else 0.0
    
    d1, _ = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if d1 == float('inf'):
        return 1.0 if option_type.lower() == 'call' else 0.0
    elif d1 == float('-inf'):
        return 0.0 if option_type.lower() == 'call' else -1.0
    
    if option_type.lower() == 'call':
        return norm.cdf(d1)
    else:  # put
        return norm.cdf(d1) - 1.0


def calculate_gamma(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """
    Calculate option gamma (rate of change of delta).
    
    Mathematical formula:
    Gamma = φ(d1) / (S * σ * √T)
    
    Where:
    φ(d1) = standard normal probability density function
    d1 = (ln(S/K) + (r + σ²/2)T) / (σ√T)
    
    Gamma is always positive and same for calls and puts.
    Gamma is highest for ATM options near expiration.
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        
    Returns:
        float: Option gamma (always >= 0)
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_inputs(S, K, T, r, sigma)
    
    # Handle edge cases
    if T == 0 or sigma == 0:
        return 0.0
    
    d1, _ = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if abs(d1) > 10:  # Very far from ATM
        return 0.0
    
    sqrt_T = math.sqrt(T)
    gamma = norm_pdf(d1) / (S * sigma * sqrt_T)
    
    return max(gamma, 0.0)


def calculate_theta(S: float, K: float, T: float, r: float, sigma: float, 
                   option_type: str) -> float:
    """
    Calculate option theta (time decay per day).
    
    Mathematical formulas:
    Call Theta = -[S*φ(d1)*σ/(2√T) + r*K*e^(-rT)*N(d2)] / 365
    Put Theta = -[S*φ(d1)*σ/(2√T) - r*K*e^(-rT)*N(-d2)] / 365
    
    Where:
    φ(d1) = standard normal PDF
    N(x) = cumulative standard normal CDF
    
    Theta is typically negative (options lose value over time).
    Result is per calendar day (divided by 365).
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        option_type: 'call' or 'put'
        
    Returns:
        float: Option theta per day (typically negative)
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_inputs(S, K, T, r, sigma)
    
    if option_type.lower() not in ['call', 'put']:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")
    
    # Handle edge case: at expiration
    if T == 0:
        return 0.0
    
    d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if abs(d1) > 10:
        return 0.0
    
    sqrt_T = math.sqrt(T)
    
    # Common term for both calls and puts
    term1 = -S * norm_pdf(d1) * sigma / (2 * sqrt_T)
    
    if option_type.lower() == 'call':
        term2 = -r * K * math.exp(-r * T) * norm.cdf(d2)
        theta_annual = term1 + term2
    else:  # put
        term2 = r * K * math.exp(-r * T) * norm.cdf(-d2)
        theta_annual = term1 + term2
    
    # Convert to per-day theta
    theta_per_day = theta_annual / 365.0
    
    return theta_per_day


def calculate_vega(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """
    Calculate option vega (sensitivity to volatility per 1% change).
    
    Mathematical formula:
    Vega = S * √T * φ(d1) / 100
    
    Where:
    φ(d1) = standard normal probability density function
    d1 = (ln(S/K) + (r + σ²/2)T) / (σ√T)
    
    Vega is always positive and same for calls and puts.
    Result is per 1% change in volatility (e.g., 20% to 21%).
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        
    Returns:
        float: Option vega per 1% volatility change (always >= 0)
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_inputs(S, K, T, r, sigma)
    
    # Handle edge cases
    if T == 0:
        return 0.0
    
    d1, _ = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if abs(d1) > 10:
        return 0.0
    
    sqrt_T = math.sqrt(T)
    vega = S * sqrt_T * norm_pdf(d1) / 100.0  # Per 1% change
    
    return max(vega, 0.0)


def calculate_rho(S: float, K: float, T: float, r: float, sigma: float, 
                 option_type: str) -> float:
    """
    Calculate option rho (sensitivity to interest rate per 1% change).
    
    Mathematical formulas:
    Call Rho = K * T * e^(-rT) * N(d2) / 100
    Put Rho = -K * T * e^(-rT) * N(-d2) / 100
    
    Where:
    N(x) = cumulative standard normal distribution
    d2 = d1 - σ√T
    
    Call rho is positive (higher rates increase call values).
    Put rho is negative (higher rates decrease put values).
    Result is per 1% change in interest rate (e.g., 5% to 6%).
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        option_type: 'call' or 'put'
        
    Returns:
        float: Option rho per 1% interest rate change
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_inputs(S, K, T, r, sigma)
    
    if option_type.lower() not in ['call', 'put']:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")
    
    # Handle edge case: at expiration
    if T == 0:
        return 0.0
    
    _, d2 = _calculate_d1_d2(S, K, T, r, sigma)
    
    # Handle extreme cases
    if d2 == float('inf'):
        multiplier = 1.0 if option_type.lower() == 'call' else 0.0
    elif d2 == float('-inf'):
        multiplier = 0.0 if option_type.lower() == 'call' else 1.0
    else:
        if option_type.lower() == 'call':
            multiplier = norm.cdf(d2)
        else:  # put
            multiplier = -norm.cdf(-d2)
    
    rho = K * T * math.exp(-r * T) * multiplier / 100.0  # Per 1% change
    
    return rho


def calculate_all_greeks(S: float, K: float, T: float, r: float, sigma: float, 
                        option_type: str) -> Dict[str, float]:
    """
    Calculate all Greeks for an option in one function call.
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        option_type: 'call' or 'put'
        
    Returns:
        Dict[str, float]: Dictionary containing all Greeks:
            - 'delta': Option delta [-1, 1]
            - 'gamma': Option gamma [0, ∞)
            - 'theta': Option theta per day (typically negative)
            - 'vega': Option vega per 1% vol change [0, ∞)
            - 'rho': Option rho per 1% rate change
            
    Raises:
        ValueError: If inputs are invalid
        
    Example:
        >>> greeks = calculate_all_greeks(100, 100, 0.25, 0.05, 0.2, 'call')
        >>> print(f"Delta: {greeks['delta']:.3f}")
        >>> print(f"Gamma: {greeks['gamma']:.4f}")
    """
    # Validate inputs once
    _validate_inputs(S, K, T, r, sigma)
    
    if option_type.lower() not in ['call', 'put']:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")
    
    return {
        'delta': calculate_delta(S, K, T, r, sigma, option_type),
        'gamma': calculate_gamma(S, K, T, r, sigma),
        'theta': calculate_theta(S, K, T, r, sigma, option_type),
        'vega': calculate_vega(S, K, T, r, sigma),
        'rho': calculate_rho(S, K, T, r, sigma, option_type)
    }


def validate_greeks_ranges(greeks: Dict[str, float], option_type: str) -> bool:
    """
    Validate that calculated Greeks are within expected ranges.
    
    Expected ranges:
    - Delta: Call [0, 1], Put [-1, 0]
    - Gamma: [0, ∞)
    - Theta: Typically negative for long positions
    - Vega: [0, ∞)
    - Rho: Call typically positive, Put typically negative
    
    Args:
        greeks: Dictionary of Greeks from calculate_all_greeks()
        option_type: 'call' or 'put'
        
    Returns:
        bool: True if all Greeks are in valid ranges
    """
    delta = greeks['delta']
    gamma = greeks['gamma']
    vega = greeks['vega']
    
    # Check delta range
    if option_type.lower() == 'call':
        if not (0 <= delta <= 1):
            return False
    else:  # put
        if not (-1 <= delta <= 0):
            return False
    
    # Check gamma is non-negative
    if gamma < 0:
        return False
    
    # Check vega is non-negative
    if vega < 0:
        return False
    
    return True


def greeks_summary_table(S: float, strikes: list, T: float, r: float, 
                        sigma: float, option_type: str) -> str:
    """
    Generate a formatted table of Greeks for multiple strikes.
    
    Args:
        S: Current stock price
        strikes: List of strike prices
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        option_type: 'call' or 'put'
        
    Returns:
        str: Formatted table as string
    """
    lines = []
    lines.append(f"Greeks Summary - {option_type.title()}s (S=${S}, T={T:.2f}yr, σ={sigma:.1%})")
    lines.append("-" * 70)
    lines.append("Strike   Delta   Gamma   Theta    Vega     Rho")
    lines.append("-" * 70)
    
    for K in strikes:
        greeks = calculate_all_greeks(S, K, T, r, sigma, option_type)
        lines.append(
            f"{K:6.0f}  {greeks['delta']:6.3f}  {greeks['gamma']:6.4f}  "
            f"{greeks['theta']:6.3f}  {greeks['vega']:6.3f}  {greeks['rho']:6.3f}"
        )
    
    return "\n".join(lines)