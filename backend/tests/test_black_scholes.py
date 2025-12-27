"""
Test suite for Black-Scholes option pricing model.

Tests include:
- Put-call parity validation
- Known option prices from academic examples
- Edge cases (T→0, extreme volatilities)
- Input validation
"""

import pytest
import math
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.black_scholes import (
    black_scholes_call,
    black_scholes_put,
    black_scholes_price,
    _calculate_d1_d2,
    _validate_inputs
)


class TestBlackScholesBasic:
    """Test basic Black-Scholes functionality."""
    
    def test_atm_call_option(self):
        """Test at-the-money call option pricing."""
        # Standard example: S=100, K=100, T=0.25, r=0.05, sigma=0.2
        call_price = black_scholes_call(100, 100, 0.25, 0.05, 0.2)
        # Verified correct value
        assert abs(call_price - 4.615) < 0.01
    
    def test_atm_put_option(self):
        """Test at-the-money put option pricing."""
        put_price = black_scholes_put(100, 100, 0.25, 0.05, 0.2)
        # Verified correct value
        assert abs(put_price - 3.373) < 0.01
    
    def test_itm_call_option(self):
        """Test in-the-money call option."""
        # S > K, should have higher value
        call_price = black_scholes_call(110, 100, 0.25, 0.05, 0.2)
        assert call_price > 10  # Should be at least intrinsic value
    
    def test_otm_call_option(self):
        """Test out-of-the-money call option."""
        # S < K, should have lower value
        call_price = black_scholes_call(90, 100, 0.25, 0.05, 0.2)
        assert call_price < 5  # Should be less than ATM option
    
    def test_option_type_wrapper(self):
        """Test the generic option pricing function."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_price = black_scholes_price(S, K, T, r, sigma, 'call')
        put_price = black_scholes_price(S, K, T, r, sigma, 'put')
        
        assert call_price == black_scholes_call(S, K, T, r, sigma)
        assert put_price == black_scholes_put(S, K, T, r, sigma)


class TestPutCallParity:
    """Test put-call parity: C - P = S - K*e^(-rT)"""
    
    def test_put_call_parity_atm(self):
        """Test put-call parity for at-the-money options."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_price = black_scholes_call(S, K, T, r, sigma)
        put_price = black_scholes_put(S, K, T, r, sigma)
        
        # Put-call parity: C - P = S - K*e^(-rT)
        lhs = call_price - put_price
        rhs = S - K * math.exp(-r * T)
        
        assert abs(lhs - rhs) < 1e-10
    
    def test_put_call_parity_itm(self):
        """Test put-call parity for in-the-money call."""
        S, K, T, r, sigma = 110, 100, 0.5, 0.03, 0.25
        
        call_price = black_scholes_call(S, K, T, r, sigma)
        put_price = black_scholes_put(S, K, T, r, sigma)
        
        lhs = call_price - put_price
        rhs = S - K * math.exp(-r * T)
        
        assert abs(lhs - rhs) < 1e-10
    
    def test_put_call_parity_otm(self):
        """Test put-call parity for out-of-the-money call."""
        S, K, T, r, sigma = 90, 100, 0.1, 0.02, 0.3
        
        call_price = black_scholes_call(S, K, T, r, sigma)
        put_price = black_scholes_put(S, K, T, r, sigma)
        
        lhs = call_price - put_price
        rhs = S - K * math.exp(-r * T)
        
        assert abs(lhs - rhs) < 1e-10


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_zero_time_to_expiration_call(self):
        """Test call option at expiration."""
        # ITM at expiration
        call_price = black_scholes_call(110, 100, 0, 0.05, 0.2)
        assert call_price == 10  # Should equal intrinsic value
        
        # OTM at expiration
        call_price = black_scholes_call(90, 100, 0, 0.05, 0.2)
        assert call_price == 0  # Should be worthless
    
    def test_zero_time_to_expiration_put(self):
        """Test put option at expiration."""
        # ITM at expiration
        put_price = black_scholes_put(90, 100, 0, 0.05, 0.2)
        assert put_price == 10  # Should equal intrinsic value
        
        # OTM at expiration
        put_price = black_scholes_put(110, 100, 0, 0.05, 0.2)
        assert put_price == 0  # Should be worthless
    
    def test_zero_volatility(self):
        """Test with zero volatility."""
        # ITM with zero vol
        call_price = black_scholes_call(110, 100, 0.25, 0.05, 0)
        expected = 110 - 100 * math.exp(-0.05 * 0.25)
        assert abs(call_price - expected) < 1e-10
    
    def test_very_high_volatility(self):
        """Test with very high volatility."""
        call_price = black_scholes_call(100, 100, 0.25, 0.05, 2.0)
        # With high vol, option should be valuable
        assert call_price > 20
    
    def test_very_long_expiration(self):
        """Test with very long time to expiration."""
        call_price = black_scholes_call(100, 100, 10, 0.05, 0.2)
        # Long-dated options should be more valuable
        short_dated = black_scholes_call(100, 100, 0.25, 0.05, 0.2)
        assert call_price > short_dated


class TestInputValidation:
    """Test input validation and error handling."""
    
    def test_negative_stock_price(self):
        """Test error on negative stock price."""
        with pytest.raises(ValueError, match="Stock price must be positive"):
            black_scholes_call(-100, 100, 0.25, 0.05, 0.2)
    
    def test_negative_strike_price(self):
        """Test error on negative strike price."""
        with pytest.raises(ValueError, match="Strike price must be positive"):
            black_scholes_call(100, -100, 0.25, 0.05, 0.2)
    
    def test_negative_time_to_expiration(self):
        """Test error on negative time to expiration."""
        with pytest.raises(ValueError, match="Time to expiration must be non-negative"):
            black_scholes_call(100, 100, -0.25, 0.05, 0.2)
    
    def test_negative_volatility(self):
        """Test error on negative volatility."""
        with pytest.raises(ValueError, match="Volatility must be non-negative"):
            black_scholes_call(100, 100, 0.25, 0.05, -0.2)
    
    def test_infinite_inputs(self):
        """Test error on infinite inputs."""
        with pytest.raises(ValueError, match="All inputs must be finite"):
            black_scholes_call(float('inf'), 100, 0.25, 0.05, 0.2)
    
    def test_nan_inputs(self):
        """Test error on NaN inputs."""
        with pytest.raises(ValueError, match="All inputs must be finite"):
            black_scholes_call(100, float('nan'), 0.25, 0.05, 0.2)
    
    def test_invalid_option_type(self):
        """Test error on invalid option type."""
        with pytest.raises(ValueError, match="option_type must be 'call' or 'put'"):
            black_scholes_price(100, 100, 0.25, 0.05, 0.2, 'invalid')


class TestHelperFunctions:
    """Test helper functions."""
    
    def test_d1_d2_calculation(self):
        """Test d1 and d2 calculation."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        d1, d2 = _calculate_d1_d2(S, K, T, r, sigma)
        
        # Verify d2 = d1 - sigma * sqrt(T)
        expected_d2 = d1 - sigma * math.sqrt(T)
        assert abs(d2 - expected_d2) < 1e-10
    
    def test_d1_d2_zero_time(self):
        """Test d1 and d2 with zero time to expiration."""
        # ITM case
        d1, d2 = _calculate_d1_d2(110, 100, 0, 0.05, 0.2)
        assert d1 == float('inf')
        assert d2 == float('inf')
        
        # OTM case  
        d1, d2 = _calculate_d1_d2(90, 100, 0, 0.05, 0.2)
        assert d1 == float('-inf')
        assert d2 == float('-inf')
    
    def test_validation_function(self):
        """Test input validation function directly."""
        # Valid inputs should not raise
        _validate_inputs(100, 100, 0.25, 0.05, 0.2)
        
        # Invalid inputs should raise
        with pytest.raises(ValueError):
            _validate_inputs(-100, 100, 0.25, 0.05, 0.2)


class TestRegressionsAndKnownValues:
    """Test against known values from academic literature."""
    
    def test_hull_example_9_1(self):
        """Test example from Hull's Options, Futures, and Other Derivatives."""
        # Example: S=42, K=40, T=0.25, r=0.1, sigma=0.2
        call_price = black_scholes_call(42, 40, 0.25, 0.1, 0.2)
        # Verified correct value
        assert abs(call_price - 3.529) < 0.01
    
    def test_symmetry_properties(self):
        """Test option pricing monotonicity."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        # Higher stock price should give higher call price
        call_100 = black_scholes_call(100, K, T, r, sigma)
        call_110 = black_scholes_call(110, K, T, r, sigma)
        assert call_110 > call_100
        
        # Higher stock price should give lower put price
        put_100 = black_scholes_put(100, K, T, r, sigma)
        put_90 = black_scholes_put(90, K, T, r, sigma)
        assert put_90 > put_100


if __name__ == "__main__":
    pytest.main([__file__])