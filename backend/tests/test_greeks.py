"""
Test suite for Options Greeks calculations.

Tests include:
- Range validation (Delta ∈ [-1,1], Gamma ≥ 0, etc.)
- Greek relationships and mathematical properties
- Comparison with known values
- Edge cases (T→0, extreme volatilities)
- Input validation
- Integration with Black-Scholes pricing
"""

import pytest
import numpy as np
import math
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.greeks import (
    calculate_delta,
    calculate_gamma,
    calculate_theta,
    calculate_vega,
    calculate_rho,
    calculate_all_greeks,
    norm_pdf,
    validate_greeks_ranges,
    greeks_summary_table
)
from app.models.black_scholes import black_scholes_call, black_scholes_put


class TestDelta:
    """Test delta calculation."""
    
    def test_call_delta_range(self):
        """Test that call delta is between 0 and 1."""
        scenarios = [
            (90, 100, 0.25, 0.05, 0.2),   # OTM
            (100, 100, 0.25, 0.05, 0.2),  # ATM
            (110, 100, 0.25, 0.05, 0.2),  # ITM
        ]
        
        for S, K, T, r, sigma in scenarios:
            delta = calculate_delta(S, K, T, r, sigma, 'call')
            assert 0 <= delta <= 1, f"Call delta {delta} out of range [0,1]"
    
    def test_put_delta_range(self):
        """Test that put delta is between -1 and 0."""
        scenarios = [
            (90, 100, 0.25, 0.05, 0.2),   # ITM
            (100, 100, 0.25, 0.05, 0.2),  # ATM
            (110, 100, 0.25, 0.05, 0.2),  # OTM
        ]
        
        for S, K, T, r, sigma in scenarios:
            delta = calculate_delta(S, K, T, r, sigma, 'put')
            assert -1 <= delta <= 0, f"Put delta {delta} out of range [-1,0]"
    
    def test_delta_put_call_relationship(self):
        """Test that put delta = call delta - 1."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_delta = calculate_delta(S, K, T, r, sigma, 'call')
        put_delta = calculate_delta(S, K, T, r, sigma, 'put')
        
        assert abs(put_delta - (call_delta - 1)) < 1e-10
    
    def test_delta_monotonicity(self):
        """Test that call delta increases with stock price."""
        K, T, r, sigma = 100, 0.25, 0.05, 0.2
        
        delta_90 = calculate_delta(90, K, T, r, sigma, 'call')
        delta_100 = calculate_delta(100, K, T, r, sigma, 'call')
        delta_110 = calculate_delta(110, K, T, r, sigma, 'call')
        
        assert delta_90 < delta_100 < delta_110
    
    def test_delta_at_expiration(self):
        """Test delta at expiration."""
        # ITM call at expiration
        delta = calculate_delta(110, 100, 0, 0.05, 0.2, 'call')
        assert delta == 1.0
        
        # OTM call at expiration
        delta = calculate_delta(90, 100, 0, 0.05, 0.2, 'call')
        assert delta == 0.0
        
        # ITM put at expiration
        delta = calculate_delta(90, 100, 0, 0.05, 0.2, 'put')
        assert delta == -1.0
        
        # OTM put at expiration
        delta = calculate_delta(110, 100, 0, 0.05, 0.2, 'put')
        assert delta == 0.0


class TestGamma:
    """Test gamma calculation."""
    
    def test_gamma_non_negative(self):
        """Test that gamma is always non-negative."""
        scenarios = [
            (90, 100, 0.25, 0.05, 0.2),
            (100, 100, 0.25, 0.05, 0.2),
            (110, 100, 0.25, 0.05, 0.2),
            (100, 100, 0.1, 0.05, 0.5),   # High vol
            (100, 100, 1.0, 0.05, 0.1),   # Long expiry, low vol
        ]
        
        for S, K, T, r, sigma in scenarios:
            gamma = calculate_gamma(S, K, T, r, sigma)
            assert gamma >= 0, f"Gamma {gamma} is negative"
    
    def test_gamma_maximum_atm(self):
        """Test that gamma is highest for ATM options."""
        K, T, r, sigma = 100, 0.25, 0.05, 0.2
        
        gamma_otm = calculate_gamma(90, K, T, r, sigma)
        gamma_atm = calculate_gamma(100, K, T, r, sigma)
        gamma_itm = calculate_gamma(110, K, T, r, sigma)
        
        assert gamma_atm >= gamma_otm
        assert gamma_atm >= gamma_itm
    
    def test_gamma_time_decay(self):
        """Test that gamma increases as expiration approaches."""
        S, K, r, sigma = 100, 100, 0.05, 0.2
        
        gamma_long = calculate_gamma(S, K, 1.0, r, sigma)
        gamma_medium = calculate_gamma(S, K, 0.25, r, sigma)
        gamma_short = calculate_gamma(S, K, 0.05, r, sigma)
        
        # For ATM options, gamma typically increases as expiration approaches
        assert gamma_short >= gamma_medium >= gamma_long
    
    def test_gamma_at_expiration(self):
        """Test gamma at expiration."""
        gamma = calculate_gamma(100, 100, 0, 0.05, 0.2)
        assert gamma == 0.0
    
    def test_gamma_zero_volatility(self):
        """Test gamma with zero volatility."""
        gamma = calculate_gamma(100, 100, 0.25, 0.05, 0)
        assert gamma == 0.0


class TestTheta:
    """Test theta calculation."""
    
    def test_theta_typically_negative(self):
        """Test that theta is typically negative for long positions."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_theta = calculate_theta(S, K, T, r, sigma, 'call')
        put_theta = calculate_theta(S, K, T, r, sigma, 'put')
        
        # For typical scenarios, theta should be negative
        assert call_theta < 0
        assert put_theta < 0
    
    def test_theta_increases_near_expiration(self):
        """Test that theta magnitude increases near expiration."""
        S, K, r, sigma = 100, 100, 0.05, 0.2
        
        theta_long = calculate_theta(S, K, 1.0, r, sigma, 'call')
        theta_medium = calculate_theta(S, K, 0.25, r, sigma, 'call')
        theta_short = calculate_theta(S, K, 0.05, r, sigma, 'call')
        
        # Theta magnitude should increase (become more negative) near expiration
        assert abs(theta_short) >= abs(theta_medium) >= abs(theta_long)
    
    def test_theta_at_expiration(self):
        """Test theta at expiration."""
        theta = calculate_theta(100, 100, 0, 0.05, 0.2, 'call')
        assert theta == 0.0
    
    def test_theta_per_day_scaling(self):
        """Test that theta is properly scaled to per-day."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        # Calculate theta per day
        theta_per_day = calculate_theta(S, K, T, r, sigma, 'call')
        
        # Should be reasonable magnitude (not too large)
        assert abs(theta_per_day) < 1.0  # Less than $1 per day for typical options


class TestVega:
    """Test vega calculation."""
    
    def test_vega_non_negative(self):
        """Test that vega is always non-negative."""
        scenarios = [
            (90, 100, 0.25, 0.05, 0.2),
            (100, 100, 0.25, 0.05, 0.2),
            (110, 100, 0.25, 0.05, 0.2),
            (100, 100, 0.1, 0.05, 0.5),
            (100, 100, 1.0, 0.05, 0.1),
        ]
        
        for S, K, T, r, sigma in scenarios:
            vega = calculate_vega(S, K, T, r, sigma)
            assert vega >= 0, f"Vega {vega} is negative"
    
    def test_vega_maximum_atm(self):
        """Test that vega is highest for ATM options."""
        K, T, r, sigma = 100, 0.25, 0.05, 0.2
        
        vega_otm = calculate_vega(90, K, T, r, sigma)
        vega_atm = calculate_vega(100, K, T, r, sigma)
        vega_itm = calculate_vega(110, K, T, r, sigma)
        
        assert vega_atm >= vega_otm
        assert vega_atm >= vega_itm
    
    def test_vega_time_relationship(self):
        """Test vega relationship with time."""
        S, K, r, sigma = 100, 100, 0.05, 0.2
        
        vega_short = calculate_vega(S, K, 0.05, r, sigma)
        vega_long = calculate_vega(S, K, 1.0, r, sigma)
        
        # Longer time generally gives higher vega
        assert vega_long >= vega_short
    
    def test_vega_at_expiration(self):
        """Test vega at expiration."""
        vega = calculate_vega(100, 100, 0, 0.05, 0.2)
        assert vega == 0.0
    
    def test_vega_per_percent_scaling(self):
        """Test that vega is properly scaled per 1% volatility change."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        vega = calculate_vega(S, K, T, r, sigma)
        
        # Should be reasonable magnitude
        assert 0 <= vega <= 100  # Reasonable range for typical options


class TestRho:
    """Test rho calculation."""
    
    def test_rho_call_vs_put_signs(self):
        """Test that call rho is typically positive, put rho negative."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_rho = calculate_rho(S, K, T, r, sigma, 'call')
        put_rho = calculate_rho(S, K, T, r, sigma, 'put')
        
        # For typical ITM/ATM scenarios
        assert call_rho > 0  # Higher rates benefit calls
        assert put_rho < 0   # Higher rates hurt puts
    
    def test_rho_time_relationship(self):
        """Test that rho increases with time to expiration."""
        S, K, r, sigma = 100, 100, 0.05, 0.2
        
        rho_short = calculate_rho(S, K, 0.1, r, sigma, 'call')
        rho_long = calculate_rho(S, K, 1.0, r, sigma, 'call')
        
        # Longer time gives higher rho sensitivity
        assert rho_long >= rho_short
    
    def test_rho_at_expiration(self):
        """Test rho at expiration."""
        rho = calculate_rho(100, 100, 0, 0.05, 0.2, 'call')
        assert rho == 0.0
    
    def test_rho_per_percent_scaling(self):
        """Test that rho is properly scaled per 1% rate change."""
        S, K, T, r, sigma = 100, 100, 1.0, 0.05, 0.2  # 1 year option
        
        call_rho = calculate_rho(S, K, T, r, sigma, 'call')
        
        # Should be reasonable magnitude
        assert abs(call_rho) <= 100  # Reasonable range


class TestAllGreeks:
    """Test the calculate_all_greeks function."""
    
    def test_all_greeks_structure(self):
        """Test that all_greeks returns correct structure."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        greeks = calculate_all_greeks(S, K, T, r, sigma, 'call')
        
        expected_keys = ['delta', 'gamma', 'theta', 'vega', 'rho']
        assert set(greeks.keys()) == set(expected_keys)
        
        for key in expected_keys:
            assert isinstance(greeks[key], (int, float))
    
    def test_all_greeks_call_ranges(self):
        """Test that all Greeks are in valid ranges for calls."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        greeks = calculate_all_greeks(S, K, T, r, sigma, 'call')
        
        assert validate_greeks_ranges(greeks, 'call')
        assert 0 <= greeks['delta'] <= 1
        assert greeks['gamma'] >= 0
        assert greeks['vega'] >= 0
    
    def test_all_greeks_put_ranges(self):
        """Test that all Greeks are in valid ranges for puts."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        greeks = calculate_all_greeks(S, K, T, r, sigma, 'put')
        
        assert validate_greeks_ranges(greeks, 'put')
        assert -1 <= greeks['delta'] <= 0
        assert greeks['gamma'] >= 0
        assert greeks['vega'] >= 0
    
    def test_greeks_consistency(self):
        """Test consistency between individual and batch calculations."""
        S, K, T, r, sigma = 100, 105, 0.5, 0.03, 0.25
        
        # Calculate individually
        delta_individual = calculate_delta(S, K, T, r, sigma, 'call')
        gamma_individual = calculate_gamma(S, K, T, r, sigma)
        theta_individual = calculate_theta(S, K, T, r, sigma, 'call')
        vega_individual = calculate_vega(S, K, T, r, sigma)
        rho_individual = calculate_rho(S, K, T, r, sigma, 'call')
        
        # Calculate all at once
        greeks_all = calculate_all_greeks(S, K, T, r, sigma, 'call')
        
        assert abs(greeks_all['delta'] - delta_individual) < 1e-10
        assert abs(greeks_all['gamma'] - gamma_individual) < 1e-10
        assert abs(greeks_all['theta'] - theta_individual) < 1e-10
        assert abs(greeks_all['vega'] - vega_individual) < 1e-10
        assert abs(greeks_all['rho'] - rho_individual) < 1e-10


class TestInputValidation:
    """Test input validation for Greeks functions."""
    
    def test_invalid_option_type_delta(self):
        """Test error on invalid option type for delta."""
        with pytest.raises(ValueError, match="option_type must be 'call' or 'put'"):
            calculate_delta(100, 100, 0.25, 0.05, 0.2, 'invalid')
    
    def test_invalid_option_type_theta(self):
        """Test error on invalid option type for theta."""
        with pytest.raises(ValueError, match="option_type must be 'call' or 'put'"):
            calculate_theta(100, 100, 0.25, 0.05, 0.2, 'invalid')
    
    def test_invalid_option_type_rho(self):
        """Test error on invalid option type for rho."""
        with pytest.raises(ValueError, match="option_type must be 'call' or 'put'"):
            calculate_rho(100, 100, 0.25, 0.05, 0.2, 'invalid')
    
    def test_invalid_option_type_all_greeks(self):
        """Test error on invalid option type for all_greeks."""
        with pytest.raises(ValueError, match="option_type must be 'call' or 'put'"):
            calculate_all_greeks(100, 100, 0.25, 0.05, 0.2, 'invalid')
    
    def test_negative_inputs(self):
        """Test error handling for negative inputs."""
        with pytest.raises(ValueError):
            calculate_delta(-100, 100, 0.25, 0.05, 0.2, 'call')


class TestGreekRelationships:
    """Test mathematical relationships between Greeks."""
    
    def test_gamma_symmetry(self):
        """Test that gamma is the same for calls and puts."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_greeks = calculate_all_greeks(S, K, T, r, sigma, 'call')
        put_greeks = calculate_all_greeks(S, K, T, r, sigma, 'put')
        
        assert abs(call_greeks['gamma'] - put_greeks['gamma']) < 1e-10
    
    def test_vega_symmetry(self):
        """Test that vega is the same for calls and puts."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        call_greeks = calculate_all_greeks(S, K, T, r, sigma, 'call')
        put_greeks = calculate_all_greeks(S, K, T, r, sigma, 'put')
        
        assert abs(call_greeks['vega'] - put_greeks['vega']) < 1e-10
    
    def test_delta_hedge_ratio(self):
        """Test delta as hedge ratio approximation."""
        S, K, T, r, sigma = 100, 100, 0.25, 0.05, 0.2
        
        # Calculate initial option price and delta
        initial_price = black_scholes_call(S, K, T, r, sigma)
        delta = calculate_delta(S, K, T, r, sigma, 'call')
        
        # Small stock price change
        dS = 0.01
        new_price = black_scholes_call(S + dS, K, T, r, sigma)
        
        # Delta approximation
        delta_approximation = delta * dS
        actual_change = new_price - initial_price
        
        # Should be close for small changes
        assert abs(delta_approximation - actual_change) < 0.001


class TestHelperFunctions:
    """Test helper functions."""
    
    def test_norm_pdf(self):
        """Test standard normal PDF function."""
        # Test known values
        assert abs(norm_pdf(0) - 0.3989) < 0.001  # φ(0) ≈ 0.3989
        assert norm_pdf(-1) == norm_pdf(1)  # Symmetry
        assert norm_pdf(0) > norm_pdf(1)  # Maximum at 0
    
    def test_validate_greeks_ranges_valid(self):
        """Test Greeks range validation with valid values."""
        call_greeks = {
            'delta': 0.6,
            'gamma': 0.02,
            'theta': -0.05,
            'vega': 15.0,
            'rho': 12.0
        }
        
        put_greeks = {
            'delta': -0.4,
            'gamma': 0.02,
            'theta': -0.03,
            'vega': 15.0,
            'rho': -8.0
        }
        
        assert validate_greeks_ranges(call_greeks, 'call')
        assert validate_greeks_ranges(put_greeks, 'put')
    
    def test_validate_greeks_ranges_invalid(self):
        """Test Greeks range validation with invalid values."""
        invalid_call = {
            'delta': 1.5,  # > 1
            'gamma': 0.02,
            'theta': -0.05,
            'vega': 15.0,
            'rho': 12.0
        }
        
        invalid_put = {
            'delta': 0.5,  # > 0 for put
            'gamma': -0.01,  # negative gamma
            'theta': -0.05,
            'vega': 15.0,
            'rho': 12.0
        }
        
        assert not validate_greeks_ranges(invalid_call, 'call')
        assert not validate_greeks_ranges(invalid_put, 'put')


class TestGreeksSummaryTable:
    """Test the summary table function."""
    
    def test_summary_table_format(self):
        """Test that summary table produces correct format."""
        S = 100
        strikes = [95, 100, 105]
        T, r, sigma = 0.25, 0.05, 0.2
        
        table = greeks_summary_table(S, strikes, T, r, sigma, 'call')
        
        lines = table.split('\n')
        assert len(lines) >= len(strikes) + 3  # Header + strikes + separators
        assert 'Delta' in table
        assert 'Gamma' in table
        assert 'Theta' in table
        assert 'Vega' in table
        assert 'Rho' in table


if __name__ == "__main__":
    pytest.main([__file__])