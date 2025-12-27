"""
Implied Volatility Calculation Module

This module implements multiple methods for calculating implied volatility:
- Newton-Raphson method (primary)
- Bisection method (fallback)
- Hybrid approach that tries Newton-Raphson first, falls back to bisection

Implied volatility is the volatility value that, when input into the Black-Scholes model,
produces a theoretical option price equal to the observed market price.
"""

import numpy as np
import math
import warnings
from typing import Optional, Union
from scipy.stats import norm

from .black_scholes import black_scholes_call, black_scholes_put, black_scholes_price


def _calculate_vega(S: float, K: float, T: float, r: float, sigma: float) -> float:
    """
    Calculate vega (sensitivity to volatility) for Black-Scholes option.
    
    Mathematical formula:
    vega = S * sqrt(T) * φ(d1)
    where φ(d1) is the standard normal probability density function
    
    Args:
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate
        sigma: Volatility
        
    Returns:
        float: Vega (same for calls and puts)
    """
    if T <= 0:
        return 0.0
    
    if sigma == 0:
        return 0.0
    
    sqrt_T = math.sqrt(T)
    d1 = (math.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrt_T)
    
    # Standard normal probability density function
    vega = S * sqrt_T * norm.pdf(d1)
    
    return vega


def _validate_iv_inputs(option_price: float, S: float, K: float, T: float, r: float, 
                       option_type: str) -> None:
    """
    Validate inputs for implied volatility calculation.
    
    Args:
        option_price: Observed market price of the option
        S: Current stock price  
        K: Strike price
        T: Time to expiration
        r: Risk-free rate
        option_type: 'call' or 'put'
        
    Raises:
        ValueError: If inputs are invalid
    """
    if option_price <= 0:
        raise ValueError(f"Option price must be positive, got {option_price}")
    
    if S <= 0:
        raise ValueError(f"Stock price must be positive, got {S}")
    
    if K <= 0:
        raise ValueError(f"Strike price must be positive, got {K}")
    
    if T <= 0:
        raise ValueError(f"Time to expiration must be positive, got {T}")
    
    if option_type.lower() not in ['call', 'put']:
        raise ValueError(f"option_type must be 'call' or 'put', got '{option_type}'")
    
    # Check if option price exceeds theoretical maximum
    if option_type.lower() == 'call':
        max_price = S  # Call can't be worth more than the stock
        if option_price > max_price:
            raise ValueError(f"Call price {option_price} exceeds maximum possible value {max_price}")
    else:  # put
        max_price = K * math.exp(-r * T)  # Put can't be worth more than discounted strike
        if option_price > max_price:
            raise ValueError(f"Put price {option_price} exceeds maximum possible value {max_price:.3f}")
    
    # Check if option price is below intrinsic value
    if option_type.lower() == 'call':
        intrinsic = max(S - K * math.exp(-r * T), 0)
    else:
        intrinsic = max(K * math.exp(-r * T) - S, 0)
    
    if option_price < intrinsic:
        warnings.warn(f"Option price {option_price:.3f} is below intrinsic value {intrinsic:.3f}")


def implied_volatility_newton_raphson(
    option_price: float,
    S: float, 
    K: float,
    T: float,
    r: float,
    option_type: str,
    initial_sigma: float = 0.3,
    tolerance: float = 1e-6,
    max_iterations: int = 100
) -> Optional[float]:
    """
    Calculate implied volatility using Newton-Raphson method.
    
    The Newton-Raphson method uses the derivative of option price with respect to
    volatility (vega) to iteratively converge on the implied volatility.
    
    Mathematical approach:
    σ_new = σ_old - (BS(σ_old) - market_price) / vega(σ_old)
    
    Args:
        option_price: Observed market price
        S: Current stock price
        K: Strike price  
        T: Time to expiration in years
        r: Risk-free interest rate
        option_type: 'call' or 'put'
        initial_sigma: Starting guess for volatility
        tolerance: Convergence tolerance
        max_iterations: Maximum number of iterations
        
    Returns:
        float or None: Implied volatility if converged, None if failed
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_iv_inputs(option_price, S, K, T, r, option_type)
    
    sigma = initial_sigma
    
    for i in range(max_iterations):
        # Calculate theoretical price and vega at current sigma
        theoretical_price = black_scholes_price(S, K, T, r, sigma, option_type)
        vega = _calculate_vega(S, K, T, r, sigma)
        
        # Calculate price difference
        price_diff = theoretical_price - option_price
        
        # Check convergence
        if abs(price_diff) < tolerance:
            return sigma
        
        # Check if vega is too small (would cause numerical issues)
        if abs(vega) < 1e-10:
            warnings.warn(f"Vega too small ({vega}) at iteration {i}, Newton-Raphson may not converge")
            break
        
        # Newton-Raphson update
        sigma_new = sigma - price_diff / vega
        
        # Ensure sigma stays positive and reasonable
        if sigma_new <= 0:
            sigma_new = sigma / 2
        elif sigma_new > 10:  # Cap at 1000% volatility
            sigma_new = 5.0
        
        # Check for convergence in sigma
        if abs(sigma_new - sigma) < tolerance:
            return sigma_new
            
        sigma = sigma_new
    
    warnings.warn(f"Newton-Raphson failed to converge after {max_iterations} iterations")
    return None


def implied_volatility_bisection(
    option_price: float,
    S: float,
    K: float, 
    T: float,
    r: float,
    option_type: str,
    lower_bound: float = 0.001,
    upper_bound: float = 5.0,
    tolerance: float = 1e-6
) -> Optional[float]:
    """
    Calculate implied volatility using bisection method.
    
    The bisection method is more robust but slower than Newton-Raphson.
    It works by repeatedly halving the search interval until convergence.
    
    Args:
        option_price: Observed market price
        S: Current stock price
        K: Strike price
        T: Time to expiration in years  
        r: Risk-free interest rate
        option_type: 'call' or 'put'
        lower_bound: Lower bound for volatility search
        upper_bound: Upper bound for volatility search
        tolerance: Convergence tolerance
        
    Returns:
        float or None: Implied volatility if converged, None if failed
        
    Raises:
        ValueError: If inputs are invalid
    """
    _validate_iv_inputs(option_price, S, K, T, r, option_type)
    
    # Check that bounds bracket the solution
    price_low = black_scholes_price(S, K, T, r, lower_bound, option_type)
    price_high = black_scholes_price(S, K, T, r, upper_bound, option_type)
    
    if price_low > option_price:
        warnings.warn(f"Lower bound {lower_bound} gives price {price_low:.3f} > target {option_price:.3f}")
        return None
        
    if price_high < option_price:
        warnings.warn(f"Upper bound {upper_bound} gives price {price_high:.3f} < target {option_price:.3f}")
        return None
    
    # Bisection algorithm
    sigma_low = lower_bound
    sigma_high = upper_bound
    
    max_iterations = int(math.log2((upper_bound - lower_bound) / tolerance)) + 1
    
    for i in range(max_iterations):
        sigma_mid = (sigma_low + sigma_high) / 2
        theoretical_price = black_scholes_price(S, K, T, r, sigma_mid, option_type)
        
        # Check convergence
        if abs(theoretical_price - option_price) < tolerance:
            return sigma_mid
            
        # Update bounds
        if theoretical_price < option_price:
            sigma_low = sigma_mid
        else:
            sigma_high = sigma_mid
            
        # Check if interval is small enough
        if sigma_high - sigma_low < tolerance:
            return (sigma_low + sigma_high) / 2
    
    warnings.warn(f"Bisection method failed to converge after {max_iterations} iterations")
    return None


def calculate_implied_volatility(
    option_price: float,
    S: float,
    K: float,
    T: float, 
    r: float,
    option_type: str,
    initial_sigma: float = 0.3,
    tolerance: float = 1e-6,
    max_iterations: int = 100,
    raise_errors: bool = False
) -> Optional[float]:
    """
    Calculate implied volatility using hybrid approach.
    
    Tries Newton-Raphson first for speed, falls back to bisection for robustness.
    This is the recommended function for general use.
    
    Args:
        option_price: Observed market price
        S: Current stock price
        K: Strike price
        T: Time to expiration in years
        r: Risk-free interest rate  
        option_type: 'call' or 'put'
        initial_sigma: Starting guess for Newton-Raphson
        tolerance: Convergence tolerance
        max_iterations: Maximum iterations for Newton-Raphson
        raise_errors: If True, raise exceptions instead of returning None
        
    Returns:
        float or None: Implied volatility if successful, None if both methods fail
        
    Example:
        >>> iv = calculate_implied_volatility(5.0, 100, 100, 0.25, 0.05, 'call')
        >>> print(f"Implied volatility: {iv:.1%}")
        Implied volatility: 20.0%
    """
    try:
        # Validate inputs first - this will raise errors for invalid inputs
        _validate_iv_inputs(option_price, S, K, T, r, option_type)
        
        # First attempt: Newton-Raphson (faster)
        iv = implied_volatility_newton_raphson(
            option_price, S, K, T, r, option_type, 
            initial_sigma, tolerance, max_iterations
        )
        
        if iv is not None and iv > 0:
            return iv
            
        # Second attempt: Bisection (more robust)
        warnings.warn("Newton-Raphson failed, trying bisection method")
        iv = implied_volatility_bisection(
            option_price, S, K, T, r, option_type,
            tolerance=tolerance
        )
        
        if iv is not None and iv > 0:
            return iv
            
        # Both methods failed
        warnings.warn("Both Newton-Raphson and bisection methods failed to converge")
        return None
        
    except Exception as e:
        if raise_errors:
            raise
        else:
            warnings.warn(f"Error in implied volatility calculation: {str(e)}")
            return None


def implied_volatility_surface(
    option_prices: np.ndarray,
    strikes: np.ndarray,
    times: np.ndarray,
    S: float,
    r: float,
    option_type: str
) -> np.ndarray:
    """
    Calculate implied volatility surface for multiple strikes and expirations.
    
    Args:
        option_prices: 2D array of option prices [times, strikes]
        strikes: Array of strike prices
        times: Array of times to expiration
        S: Current stock price
        r: Risk-free rate
        option_type: 'call' or 'put'
        
    Returns:
        np.ndarray: 2D array of implied volatilities [times, strikes]
    """
    iv_surface = np.zeros_like(option_prices)
    
    for i, T in enumerate(times):
        for j, K in enumerate(strikes):
            price = option_prices[i, j]
            if price > 0:
                iv = calculate_implied_volatility(price, S, K, T, r, option_type)
                iv_surface[i, j] = iv if iv is not None else np.nan
            else:
                iv_surface[i, j] = np.nan
    
    return iv_surface