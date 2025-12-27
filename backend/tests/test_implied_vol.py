"""
Test suite for implied volatility calculations.

Tests include:
- Round-trip tests (price → IV → price consistency)
- Convergence tests for different option types
- Comparison between Newton-Raphson and bisection methods
- Edge cases and error handling
- Performance and accuracy tests
"""

import pytest
import numpy as np
import math
import warnings
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.implied_volatility import (
    calculate_implied_volatility,
    implied_volatility_newton_raphson,
    implied_volatility_bisection,
    _calculate_vega,
    _validate_iv_inputs,
    implied_volatility_surface
)
from app.models.black_scholes import black_scholes_call, black_scholes_put, black_scholes_price


class TestVegaCalculation:
    """Test the vega calculation helper function."""
    
    def test_vega_basic(self):
        """Test basic vega calculation."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        vega = _calculate_vega(S, K, T, r, sigma)
        
        # Vega should be positive for all options
        assert vega > 0
        
        # Vega should be reasonable (typically 10-50 for ATM options)
        assert 5 < vega < 100
    
    def test_vega_zero_time(self):
        """Test vega with zero time to expiration."""
        vega = _calculate_vega(100, 100, 0, 0.05, 0.2)
        assert vega == 0.0
    
    def test_vega_zero_volatility(self):
        """Test vega with zero volatility."""
        vega = _calculate_vega(100, 100, 0.25, 0.05, 0)
        assert vega == 0.0
    
    def test_vega_increases_with_time(self):
        """Test that vega increases with time to expiration."""
        S, K, r, sigma = 100, 100, 0.05, 0.2
        
        vega_short = _calculate_vega(S, K, 0.1, r, sigma)
        vega_long = _calculate_vega(S, K, 0.5, r, sigma)
        
        assert vega_long > vega_short


class TestInputValidation:
    """Test input validation for implied volatility functions."""
    
    def test_negative_option_price(self):
        """Test error on negative option price."""
        with pytest.raises(ValueError, match="Option price must be positive"):
            calculate_implied_volatility(-1.0, 100, 100, 0.25, 0.05, 'call', raise_errors=True)
    
    def test_zero_time_to_expiration(self):
        """Test error on zero time to expiration."""
        with pytest.raises(ValueError, match="Time to expiration must be positive"):
            calculate_implied_volatility(5.0, 100, 100, 0, 0.05, 'call', raise_errors=True)
    
    def test_invalid_option_type(self):
        """Test error on invalid option type."""
        with pytest.raises(ValueError, match="option_type must be 'call' or 'put'"):
            calculate_implied_volatility(5.0, 100, 100, 0.25, 0.05, 'invalid', raise_errors=True)
    
    def test_call_price_exceeds_stock_price(self):
        """Test error when call price exceeds stock price."""
        with pytest.raises(ValueError, match="exceeds maximum possible value"):
            calculate_implied_volatility(150, 100, 100, 0.25, 0.05, 'call', raise_errors=True)
    
    def test_put_price_exceeds_discounted_strike(self):
        """Test error when put price exceeds discounted strike."""
        discounted_strike = 100 * math.exp(-0.05 * 0.25)
        with pytest.raises(ValueError, match="exceeds maximum possible value"):
            calculate_implied_volatility(discounted_strike + 1, 100, 100, 0.25, 0.05, 'put', raise_errors=True)
    
    def test_price_below_intrinsic_warning(self):
        """Test warning when option price is below intrinsic value."""
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            # ITM call with price below intrinsic value
            calculate_implied_volatility(5.0, 110, 100, 0.25, 0.05, 'call')
            assert len(w) > 0
            assert "below intrinsic value" in str(w[0].message)


class TestRoundTripAccuracy:
    """Test round-trip accuracy: known volatility → price → implied volatility."""
    
    def test_atm_call_round_trip(self):
        """Test round-trip for ATM call option."""
        S, K, T, r, original_sigma = 100, 100, 0.25, 0.05, 0.2
        
        # Calculate theoretical price
        theoretical_price = black_scholes_call(S, K, T, r, original_sigma)
        
        # Calculate implied volatility
        implied_sigma = calculate_implied_volatility(theoretical_price, S, K, T, r, 'call')
        
        assert implied_sigma is not None
        assert abs(implied_sigma - original_sigma) < 1e-6
    
    def test_atm_put_round_trip(self):
        """Test round-trip for ATM put option.""" 
        S, K, T, r, original_sigma = 100, 100, 0.25, 0.05, 0.2
        
        theoretical_price = black_scholes_put(S, K, T, r, original_sigma)
        implied_sigma = calculate_implied_volatility(theoretical_price, S, K, T, r, 'put')
        
        assert implied_sigma is not None
        assert abs(implied_sigma - original_sigma) < 1e-6
    
    def test_itm_call_round_trip(self):
        """Test round-trip for ITM call option."""
        S, K, T, r, original_sigma = 110, 100, 0.25, 0.05, 0.3
        
        theoretical_price = black_scholes_call(S, K, T, r, original_sigma)
        implied_sigma = calculate_implied_volatility(theoretical_price, S, K, T, r, 'call')
        
        assert implied_sigma is not None
        assert abs(implied_sigma - original_sigma) < 1e-5
    
    def test_otm_put_round_trip(self):
        """Test round-trip for OTM put option."""
        S, K, T, r, original_sigma = 110, 100, 0.25, 0.05, 0.25
        
        theoretical_price = black_scholes_put(S, K, T, r, original_sigma)
        implied_sigma = calculate_implied_volatility(theoretical_price, S, K, T, r, 'put')
        
        assert implied_sigma is not None
        assert abs(implied_sigma - original_sigma) < 1e-5
    
    def test_high_volatility_round_trip(self):
        """Test round-trip with high volatility."""
        S, K, T, r, original_sigma = 100, 100, 0.25, 0.05, 1.0  # 100% vol
        
        theoretical_price = black_scholes_call(S, K, T, r, original_sigma)
        implied_sigma = calculate_implied_volatility(theoretical_price, S, K, T, r, 'call')
        
        assert implied_sigma is not None
        assert abs(implied_sigma - original_sigma) < 1e-4
    
    def test_low_volatility_round_trip(self):
        """Test round-trip with low volatility."""
        S, K, T, r, original_sigma = 100, 100, 0.25, 0.05, 0.05  # 5% vol
        
        theoretical_price = black_scholes_call(S, K, T, r, original_sigma)
        implied_sigma = calculate_implied_volatility(theoretical_price, S, K, T, r, 'call')
        
        assert implied_sigma is not None
        assert abs(implied_sigma - original_sigma) < 1e-5


class TestMethodComparison:
    """Test comparison between Newton-Raphson and bisection methods."""
    
    def test_methods_agree_atm(self):
        """Test that both methods agree for ATM options."""
        S, K, T, r = 100, 100, 0.25, 0.05
        option_price = black_scholes_call(S, K, T, r, 0.2)
        
        iv_nr = implied_volatility_newton_raphson(option_price, S, K, T, r, 'call')
        iv_bisection = implied_volatility_bisection(option_price, S, K, T, r, 'call')
        
        assert iv_nr is not None
        assert iv_bisection is not None
        assert abs(iv_nr - iv_bisection) < 1e-4
    
    def test_methods_agree_itm(self):
        """Test that both methods agree for ITM options."""
        S, K, T, r = 110, 100, 0.25, 0.05
        option_price = black_scholes_call(S, K, T, r, 0.3)
        
        iv_nr = implied_volatility_newton_raphson(option_price, S, K, T, r, 'call')
        iv_bisection = implied_volatility_bisection(option_price, S, K, T, r, 'call')
        
        assert iv_nr is not None
        assert iv_bisection is not None
        assert abs(iv_nr - iv_bisection) < 1e-4
    
    def test_methods_agree_otm(self):
        """Test that both methods agree for OTM options."""
        S, K, T, r = 90, 100, 0.25, 0.05
        option_price = black_scholes_call(S, K, T, r, 0.25)
        
        iv_nr = implied_volatility_newton_raphson(option_price, S, K, T, r, 'call')
        iv_bisection = implied_volatility_bisection(option_price, S, K, T, r, 'call')
        
        assert iv_nr is not None
        assert iv_bisection is not None
        assert abs(iv_nr - iv_bisection) < 1e-4


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_very_short_expiration(self):
        """Test with very short time to expiration."""
        S, K, T, r = 100, 100, 0.01, 0.05  # ~3.6 days
        option_price = black_scholes_call(S, K, T, r, 0.5)
        
        iv = calculate_implied_volatility(option_price, S, K, T, r, 'call')
        assert iv is not None
        assert 0.1 < iv < 2.0  # Should be reasonable
    
    def test_very_long_expiration(self):
        """Test with very long time to expiration."""
        S, K, T, r = 100, 100, 2.0, 0.05  # 2 years
        option_price = black_scholes_call(S, K, T, r, 0.2)
        
        iv = calculate_implied_volatility(option_price, S, K, T, r, 'call')
        assert iv is not None
        assert abs(iv - 0.2) < 1e-5
    
    def test_deep_itm_call(self):
        """Test with deep ITM call option."""
        S, K, T, r = 150, 100, 0.25, 0.05
        option_price = black_scholes_call(S, K, T, r, 0.2)
        
        iv = calculate_implied_volatility(option_price, S, K, T, r, 'call')
        assert iv is not None
        assert abs(iv - 0.2) < 1e-3  # Relaxed tolerance for deep ITM
    
    def test_deep_otm_call(self):
        """Test with deep OTM call option."""
        S, K, T, r = 80, 120, 0.25, 0.05
        option_price = black_scholes_call(S, K, T, r, 0.4)
        
        iv = calculate_implied_volatility(option_price, S, K, T, r, 'call')
        assert iv is not None
        assert abs(iv - 0.4) < 1e-4
    
    def test_near_zero_option_price(self):
        """Test with very small option price."""
        S, K, T, r = 90, 110, 0.1, 0.05
        option_price = 0.01  # Very cheap OTM option
        
        iv = calculate_implied_volatility(option_price, S, K, T, r, 'call')
        # Should either converge or fail gracefully
        if iv is not None:
            assert iv > 0


class TestConvergenceFailures:
    """Test scenarios where convergence might fail."""
    
    def test_newton_raphson_fallback(self):
        """Test that bisection is used when Newton-Raphson fails."""
        # Create a scenario that might challenge Newton-Raphson
        S, K, T, r = 100, 100, 0.25, 0.05
        option_price = black_scholes_call(S, K, T, r, 0.001)  # Very low vol
        
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            iv = calculate_implied_volatility(option_price, S, K, T, r, 'call', 
                                            max_iterations=5)  # Force early failure
            # Should still get a result from bisection
            assert iv is not None or len(w) > 0
    
    def test_impossible_price(self):
        """Test with option price that's impossible to achieve."""
        S, K, T, r = 100, 100, 0.25, 0.05
        # Price too high for any reasonable volatility
        option_price = S - 1  # Nearly as expensive as the stock itself
        
        with warnings.catch_warnings(record=True):
            warnings.simplefilter("always")
            iv = calculate_implied_volatility(option_price, S, K, T, r, 'call')
            # Should return None or a very high volatility
            if iv is not None:
                assert iv > 2.0  # Very high vol required


class TestImpliedVolatilitySurface:
    """Test implied volatility surface calculation."""
    
    def test_iv_surface_basic(self):
        """Test basic IV surface calculation."""
        strikes = np.array([90, 95, 100, 105, 110])
        times = np.array([0.1, 0.25, 0.5])
        S, r = 100, 0.05
        
        # Create theoretical option prices
        option_prices = np.zeros((len(times), len(strikes)))
        for i, T in enumerate(times):
            for j, K in enumerate(strikes):
                option_prices[i, j] = black_scholes_call(S, K, T, r, 0.2)
        
        iv_surface = implied_volatility_surface(option_prices, strikes, times, S, r, 'call')
        
        # Should recover approximately 20% volatility
        assert iv_surface.shape == option_prices.shape
        # Check that most values are close to 0.2
        valid_values = iv_surface[~np.isnan(iv_surface)]
        assert len(valid_values) > 0
        assert np.mean(np.abs(valid_values - 0.2)) < 0.01


class TestSpecialCases:
    """Test special mathematical cases."""
    
    def test_at_expiration_itm_call(self):
        """Test call at expiration that's ITM."""
        # At expiration, option value equals intrinsic value
        S, K = 110, 100
        intrinsic_value = S - K  # = 10
        
        # For options at expiration, IV is technically undefined
        # but our function should handle it gracefully
        with warnings.catch_warnings(record=True):
            warnings.simplefilter("always")
            iv = calculate_implied_volatility(intrinsic_value, S, K, 0.001, 0.05, 'call')
            # Should either return a value or None
            if iv is not None:
                assert iv >= 0
    
    def test_put_call_iv_consistency(self):
        """Test that put and call IVs are consistent via put-call parity."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.25
        
        call_price = black_scholes_call(S, K, T, r, sigma)
        put_price = black_scholes_put(S, K, T, r, sigma)
        
        call_iv = calculate_implied_volatility(call_price, S, K, T, r, 'call')
        put_iv = calculate_implied_volatility(put_price, S, K, T, r, 'put')
        
        assert call_iv is not None
        assert put_iv is not None
        assert abs(call_iv - put_iv) < 1e-6  # Should be identical


if __name__ == "__main__":
    pytest.main([__file__])