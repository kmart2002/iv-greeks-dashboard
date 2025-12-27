"""
API routes for the IV & Greeks Dashboard.

This module defines all REST API endpoints for:
- Black-Scholes option pricing
- Implied volatility calculations  
- Greeks calculations
- Batch operations
- Risk analysis
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
import logging

from .models import (
    OptionPricingRequest, OptionPricingResponse,
    ImpliedVolatilityRequest, ImpliedVolatilityResponse,
    GreeksRequest, GreeksResponse,
    OptionChainRequest, OptionChainResponse, OptionChainItem,
    BatchPricingRequest, BatchPricingResponse, BatchPricingItem,
    RiskMetricsRequest, RiskMetricsResponse
)

from ..models import black_scholes, implied_volatility, greeks

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/pricing/black-scholes", response_model=OptionPricingResponse)
async def calculate_option_price(request: OptionPricingRequest):
    """
    Calculate option price using Black-Scholes formula.
    
    This endpoint calculates the theoretical price of a European option using
    the Black-Scholes model with the provided parameters.
    """
    try:
        price = black_scholes.black_scholes_price(
            S=request.S,
            K=request.K,
            T=request.T,
            r=request.r,
            sigma=request.sigma,
            option_type=request.option_type.value
        )
        
        return OptionPricingResponse(
            price=price,
            inputs=request
        )
        
    except Exception as e:
        logger.error(f"Error calculating option price: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/pricing/batch", response_model=BatchPricingResponse)
async def calculate_batch_pricing(request: BatchPricingRequest):
    """
    Calculate prices for multiple options in a batch operation.
    
    This endpoint efficiently processes multiple option pricing requests
    and returns comprehensive results including Greeks for each option.
    """
    try:
        results = []
        total_value = 0
        
        for option_data in request.options:
            # Calculate option price
            price = black_scholes.black_scholes_price(
                S=request.S,
                K=option_data['K'],
                T=option_data['T'],
                r=request.r,
                sigma=option_data['sigma'],
                option_type=option_data['option_type']
            )
            
            # Calculate Greeks
            option_greeks = greeks.calculate_all_greeks(
                S=request.S,
                K=option_data['K'],
                T=option_data['T'],
                r=request.r,
                sigma=option_data['sigma'],
                option_type=option_data['option_type']
            )
            
            results.append(BatchPricingItem(
                K=option_data['K'],
                T=option_data['T'],
                sigma=option_data['sigma'],
                option_type=option_data['option_type'],
                price=price,
                greeks=option_greeks
            ))
            
            total_value += price
        
        summary = {
            "total_options": len(results),
            "total_value": total_value,
            "average_price": total_value / len(results) if results else 0
        }
        
        return BatchPricingResponse(
            results=results,
            inputs=request,
            summary=summary
        )
        
    except Exception as e:
        logger.error(f"Error in batch pricing: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/implied-volatility", response_model=ImpliedVolatilityResponse)
async def calculate_implied_volatility(request: ImpliedVolatilityRequest):
    """
    Calculate implied volatility from observed option price.
    
    Uses hybrid approach: Newton-Raphson method with bisection fallback
    for robust convergence across all market scenarios.
    """
    try:
        # Try Newton-Raphson first
        iv_nr = implied_volatility.implied_volatility_newton_raphson(
            option_price=request.option_price,
            S=request.S,
            K=request.K,
            T=request.T,
            r=request.r,
            option_type=request.option_type.value,
            initial_sigma=request.initial_guess,
            tolerance=request.tolerance
        )
        
        if iv_nr is not None:
            return ImpliedVolatilityResponse(
                implied_volatility=iv_nr,
                converged=True,
                method_used="newton-raphson",
                inputs=request
            )
        
        # Fallback to bisection method
        iv_bisection = implied_volatility.implied_volatility_bisection(
            option_price=request.option_price,
            S=request.S,
            K=request.K,
            T=request.T,
            r=request.r,
            option_type=request.option_type.value,
            tolerance=request.tolerance
        )
        
        if iv_bisection is not None:
            return ImpliedVolatilityResponse(
                implied_volatility=iv_bisection,
                converged=True,
                method_used="bisection",
                inputs=request
            )
        
        # Both methods failed
        return ImpliedVolatilityResponse(
            implied_volatility=None,
            converged=False,
            method_used="failed",
            inputs=request
        )
        
    except Exception as e:
        logger.error(f"Error calculating implied volatility: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/greeks", response_model=GreeksResponse)
async def calculate_option_greeks(request: GreeksRequest):
    """
    Calculate all option Greeks (Delta, Gamma, Theta, Vega, Rho).
    
    Returns comprehensive risk metrics for the option position including
    sensitivity to price, time, volatility, and interest rate changes.
    """
    try:
        option_greeks = greeks.calculate_all_greeks(
            S=request.S,
            K=request.K,
            T=request.T,
            r=request.r,
            sigma=request.sigma,
            option_type=request.option_type.value
        )
        
        return GreeksResponse(
            delta=option_greeks['delta'],
            gamma=option_greeks['gamma'],
            theta=option_greeks['theta'],
            vega=option_greeks['vega'],
            rho=option_greeks['rho'],
            inputs=request
        )
        
    except Exception as e:
        logger.error(f"Error calculating Greeks: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/option-chain", response_model=OptionChainResponse)
async def analyze_option_chain(request: OptionChainRequest):
    """
    Analyze complete option chain for multiple strikes.
    
    Calculates prices, Greeks, and optionally implied volatilities
    for both calls and puts across all specified strikes.
    """
    try:
        chain_data = []
        total_call_volume = 0
        total_put_volume = 0
        
        for strike in request.strikes:
            # Determine moneyness
            if request.S > strike * 1.02:  # > 2% ITM threshold
                moneyness = "ITM"
            elif request.S < strike * 0.98:  # < 2% OTM threshold  
                moneyness = "OTM"
            else:
                moneyness = "ATM"
            
            # Calculate call option data
            call_price = black_scholes.black_scholes_call(
                request.S, strike, request.T, request.r, request.sigma
            )
            call_greeks_data = greeks.calculate_all_greeks(
                request.S, strike, request.T, request.r, request.sigma, 'call'
            )
            
            # Calculate put option data
            put_price = black_scholes.black_scholes_put(
                request.S, strike, request.T, request.r, request.sigma
            )
            put_greeks_data = greeks.calculate_all_greeks(
                request.S, strike, request.T, request.r, request.sigma, 'put'
            )
            
            # Calculate implied volatilities if requested
            call_iv = None
            put_iv = None
            if request.calculate_iv:
                call_iv = implied_volatility.calculate_implied_volatility(
                    call_price, request.S, strike, request.T, request.r, 'call'
                )
                put_iv = implied_volatility.calculate_implied_volatility(
                    put_price, request.S, strike, request.T, request.r, 'put'
                )
            
            chain_item = OptionChainItem(
                strike=strike,
                call_price=call_price,
                put_price=put_price,
                call_greeks=call_greeks_data,
                put_greeks=put_greeks_data,
                call_iv=call_iv,
                put_iv=put_iv,
                moneyness=moneyness
            )
            
            chain_data.append(chain_item)
            total_call_volume += call_price
            total_put_volume += put_price
        
        # Calculate summary statistics
        summary = {
            "total_strikes": len(request.strikes),
            "total_call_volume": total_call_volume,
            "total_put_volume": total_put_volume,
            "put_call_ratio": total_put_volume / total_call_volume if total_call_volume > 0 else 0,
            "spot_price": request.S,
            "expiration_days": int(request.T * 365)
        }
        
        return OptionChainResponse(
            option_chain=chain_data,
            inputs=request,
            summary=summary
        )
        
    except Exception as e:
        logger.error(f"Error analyzing option chain: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/risk-metrics", response_model=RiskMetricsResponse)
async def calculate_risk_metrics(request: RiskMetricsRequest):
    """
    Calculate portfolio risk metrics and scenario analysis.
    
    Analyzes a portfolio of option positions to compute net Greeks,
    potential P&L scenarios, and risk measures.
    """
    try:
        portfolio_value = 0
        net_greeks = {
            'delta': 0, 'gamma': 0, 'theta': 0, 'vega': 0, 'rho': 0
        }
        
        scenario_results = []
        
        # Calculate current portfolio metrics
        for position in request.positions:
            # Calculate current option price
            option_price = black_scholes.black_scholes_price(
                S=request.S,
                K=position['K'],
                T=position['T'],
                r=request.r,
                sigma=position['sigma'],
                option_type=position['option_type']
            )
            
            # Calculate position value
            position_value = option_price * position['quantity']
            portfolio_value += position_value
            
            # Calculate Greeks for this position
            position_greeks = greeks.calculate_all_greeks(
                S=request.S,
                K=position['K'],
                T=position['T'],
                r=request.r,
                sigma=position['sigma'],
                option_type=position['option_type']
            )
            
            # Add to net portfolio Greeks (weighted by quantity)
            for greek_name, greek_value in position_greeks.items():
                net_greeks[greek_name] += greek_value * position['quantity']
        
        # Scenario analysis if price scenarios provided
        if request.price_scenarios:
            for scenario_price in request.price_scenarios:
                scenario_value = 0
                
                for position in request.positions:
                    scenario_option_price = black_scholes.black_scholes_price(
                        S=scenario_price,
                        K=position['K'],
                        T=position['T'],
                        r=request.r,
                        sigma=position['sigma'],
                        option_type=position['option_type']
                    )
                    scenario_value += scenario_option_price * position['quantity']
                
                pnl = scenario_value - portfolio_value
                scenario_results.append({
                    'price': scenario_price,
                    'portfolio_value': scenario_value,
                    'pnl': pnl,
                    'pnl_percent': (pnl / abs(portfolio_value) * 100) if portfolio_value != 0 else 0
                })
        
        # Calculate max gain/loss from scenarios
        max_loss = min([s['pnl'] for s in scenario_results]) if scenario_results else None
        max_gain = max([s['pnl'] for s in scenario_results]) if scenario_results else None
        
        # Simple breakeven calculation (where portfolio delta changes sign)
        breakeven_points = []
        if abs(net_greeks['delta']) > 0.01:  # Only if significant delta exposure
            # Approximate breakeven using delta
            breakeven_estimate = request.S - portfolio_value / net_greeks['delta']
            if breakeven_estimate > 0:
                breakeven_points.append(breakeven_estimate)
        
        return RiskMetricsResponse(
            portfolio_value=portfolio_value,
            portfolio_greeks=net_greeks,
            max_loss=max_loss,
            max_gain=max_gain,
            breakeven_points=breakeven_points,
            scenario_analysis=scenario_results if scenario_results else None,
            inputs=request
        )
        
    except Exception as e:
        logger.error(f"Error calculating risk metrics: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


# Utility endpoints

@router.get("/health")
async def api_health():
    """API health check endpoint."""
    return {"status": "healthy", "api_version": "v1"}


@router.get("/models/info")
async def get_model_info():
    """Get information about the mathematical models used."""
    return {
        "black_scholes": {
            "description": "European option pricing using Black-Scholes formula",
            "assumptions": [
                "Constant volatility",
                "Constant risk-free rate", 
                "No dividends",
                "European exercise only",
                "Efficient markets"
            ]
        },
        "implied_volatility": {
            "description": "Volatility implied by market option prices",
            "methods": ["Newton-Raphson", "Bisection"],
            "convergence_tolerance": 1e-6
        },
        "greeks": {
            "description": "Option sensitivities to various parameters",
            "calculations": {
                "delta": "Price sensitivity to underlying movement",
                "gamma": "Delta sensitivity to underlying movement", 
                "theta": "Time decay (per day)",
                "vega": "Volatility sensitivity (per 1% change)",
                "rho": "Interest rate sensitivity (per 1% change)"
            }
        }
    }