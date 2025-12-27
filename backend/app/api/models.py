"""
Pydantic models for API request/response validation.

These models define the structure and validation rules for all API endpoints.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Literal, Any
from enum import Enum


class OptionType(str, Enum):
    """Option type enumeration."""
    CALL = "call"
    PUT = "put"


class OptionPricingRequest(BaseModel):
    """Request model for Black-Scholes option pricing."""
    S: float = Field(..., gt=0, description="Current stock price")
    K: float = Field(..., gt=0, description="Strike price")
    T: float = Field(..., ge=0, description="Time to expiration in years")
    r: float = Field(..., description="Risk-free interest rate (as decimal)")
    sigma: float = Field(..., ge=0, description="Volatility (as decimal)")
    option_type: OptionType = Field(..., description="Option type: 'call' or 'put'")

    class Config:
        json_schema_extra = {
            "example": {
                "S": 100.0,
                "K": 100.0,
                "T": 0.25,
                "r": 0.05,
                "sigma": 0.2,
                "option_type": "call"
            }
        }


class OptionPricingResponse(BaseModel):
    """Response model for option pricing."""
    price: float = Field(..., description="Option price")
    inputs: OptionPricingRequest = Field(..., description="Input parameters used")

    class Config:
        json_schema_extra = {
            "example": {
                "price": 4.615,
                "inputs": {
                    "S": 100.0,
                    "K": 100.0,
                    "T": 0.25,
                    "r": 0.05,
                    "sigma": 0.2,
                    "option_type": "call"
                }
            }
        }


class ImpliedVolatilityRequest(BaseModel):
    """Request model for implied volatility calculation."""
    option_price: float = Field(..., gt=0, description="Observed market option price")
    S: float = Field(..., gt=0, description="Current stock price")
    K: float = Field(..., gt=0, description="Strike price")
    T: float = Field(..., gt=0, description="Time to expiration in years")
    r: float = Field(..., description="Risk-free interest rate (as decimal)")
    option_type: OptionType = Field(..., description="Option type: 'call' or 'put'")
    initial_guess: Optional[float] = Field(0.3, gt=0, le=5.0, description="Initial volatility guess")
    tolerance: Optional[float] = Field(1e-6, gt=0, description="Convergence tolerance")

    class Config:
        json_schema_extra = {
            "example": {
                "option_price": 5.5,
                "S": 100.0,
                "K": 105.0,
                "T": 0.5,
                "r": 0.03,
                "option_type": "call",
                "initial_guess": 0.3,
                "tolerance": 1e-6
            }
        }


class ImpliedVolatilityResponse(BaseModel):
    """Response model for implied volatility calculation."""
    implied_volatility: Optional[float] = Field(..., description="Calculated implied volatility")
    converged: bool = Field(..., description="Whether calculation converged")
    method_used: str = Field(..., description="Method used (newton-raphson, bisection, or failed)")
    inputs: ImpliedVolatilityRequest = Field(..., description="Input parameters used")

    class Config:
        json_schema_extra = {
            "example": {
                "implied_volatility": 0.247,
                "converged": True,
                "method_used": "newton-raphson",
                "inputs": {
                    "option_price": 5.5,
                    "S": 100.0,
                    "K": 105.0,
                    "T": 0.5,
                    "r": 0.03,
                    "option_type": "call"
                }
            }
        }


class GreeksRequest(BaseModel):
    """Request model for Greeks calculation."""
    S: float = Field(..., gt=0, description="Current stock price")
    K: float = Field(..., gt=0, description="Strike price")
    T: float = Field(..., ge=0, description="Time to expiration in years")
    r: float = Field(..., description="Risk-free interest rate (as decimal)")
    sigma: float = Field(..., ge=0, description="Volatility (as decimal)")
    option_type: OptionType = Field(..., description="Option type: 'call' or 'put'")

    class Config:
        json_schema_extra = {
            "example": {
                "S": 100.0,
                "K": 100.0,
                "T": 0.25,
                "r": 0.05,
                "sigma": 0.2,
                "option_type": "call"
            }
        }


class GreeksResponse(BaseModel):
    """Response model for Greeks calculation."""
    delta: float = Field(..., description="Delta - price sensitivity to underlying")
    gamma: float = Field(..., description="Gamma - delta sensitivity to underlying")
    theta: float = Field(..., description="Theta - time decay per day")
    vega: float = Field(..., description="Vega - volatility sensitivity per 1%")
    rho: float = Field(..., description="Rho - interest rate sensitivity per 1%")
    inputs: GreeksRequest = Field(..., description="Input parameters used")

    class Config:
        json_schema_extra = {
            "example": {
                "delta": 0.5695,
                "gamma": 0.0393,
                "theta": -0.0287,
                "vega": 0.1964,
                "rho": 0.1308,
                "inputs": {
                    "S": 100.0,
                    "K": 100.0,
                    "T": 0.25,
                    "r": 0.05,
                    "sigma": 0.2,
                    "option_type": "call"
                }
            }
        }


class OptionChainRequest(BaseModel):
    """Request model for option chain analysis."""
    S: float = Field(..., gt=0, description="Current stock price")
    strikes: List[float] = Field(..., min_items=1, description="List of strike prices")
    T: float = Field(..., gt=0, description="Time to expiration in years")
    r: float = Field(..., description="Risk-free interest rate")
    sigma: float = Field(..., gt=0, description="Volatility (for pricing)")
    calculate_iv: Optional[bool] = Field(False, description="Calculate implied volatilities")

    @validator('strikes')
    def validate_strikes(cls, v):
        if not all(strike > 0 for strike in v):
            raise ValueError("All strike prices must be positive")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "S": 100.0,
                "strikes": [90, 95, 100, 105, 110],
                "T": 0.25,
                "r": 0.05,
                "sigma": 0.2,
                "calculate_iv": False
            }
        }


class OptionChainItem(BaseModel):
    """Single option in an option chain."""
    strike: float = Field(..., description="Strike price")
    call_price: float = Field(..., description="Call option price")
    put_price: float = Field(..., description="Put option price")
    call_greeks: Dict[str, float] = Field(..., description="Call option Greeks")
    put_greeks: Dict[str, float] = Field(..., description="Put option Greeks")
    call_iv: Optional[float] = Field(None, description="Call implied volatility")
    put_iv: Optional[float] = Field(None, description="Put implied volatility")
    moneyness: str = Field(..., description="Option moneyness (ITM/ATM/OTM)")


class OptionChainResponse(BaseModel):
    """Response model for option chain analysis."""
    option_chain: List[OptionChainItem] = Field(..., description="Option chain data")
    inputs: OptionChainRequest = Field(..., description="Input parameters used")
    summary: Dict[str, Any] = Field(..., description="Chain summary statistics")


class BatchPricingRequest(BaseModel):
    """Request model for batch option pricing."""
    S: float = Field(..., gt=0, description="Current stock price")
    r: float = Field(..., description="Risk-free interest rate")
    options: List[Dict] = Field(..., min_items=1, description="List of options to price")

    @validator('options')
    def validate_options(cls, v):
        required_fields = {'K', 'T', 'sigma', 'option_type'}
        for i, option in enumerate(v):
            if not all(field in option for field in required_fields):
                raise ValueError(f"Option {i} missing required fields: {required_fields}")
            if option['K'] <= 0:
                raise ValueError(f"Option {i} strike price must be positive")
            if option['T'] < 0:
                raise ValueError(f"Option {i} time to expiration must be non-negative")
            if option['sigma'] < 0:
                raise ValueError(f"Option {i} volatility must be non-negative")
            if option['option_type'] not in ['call', 'put']:
                raise ValueError(f"Option {i} type must be 'call' or 'put'")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "S": 100.0,
                "r": 0.05,
                "options": [
                    {"K": 95, "T": 0.25, "sigma": 0.2, "option_type": "call"},
                    {"K": 100, "T": 0.25, "sigma": 0.2, "option_type": "call"},
                    {"K": 105, "T": 0.25, "sigma": 0.2, "option_type": "call"}
                ]
            }
        }


class BatchPricingItem(BaseModel):
    """Single item in batch pricing response."""
    K: float = Field(..., description="Strike price")
    T: float = Field(..., description="Time to expiration")
    sigma: float = Field(..., description="Volatility used")
    option_type: str = Field(..., description="Option type")
    price: float = Field(..., description="Calculated price")
    greeks: Dict[str, float] = Field(..., description="Option Greeks")


class BatchPricingResponse(BaseModel):
    """Response model for batch option pricing."""
    results: List[BatchPricingItem] = Field(..., description="Pricing results")
    inputs: BatchPricingRequest = Field(..., description="Input parameters used")
    summary: Dict[str, Any] = Field(..., description="Batch summary statistics")


class RiskMetricsRequest(BaseModel):
    """Request model for portfolio risk metrics."""
    positions: List[Dict] = Field(..., min_items=1, description="List of option positions")
    S: float = Field(..., gt=0, description="Current stock price")
    r: float = Field(..., description="Risk-free interest rate")
    price_scenarios: Optional[List[float]] = Field(None, description="Price scenarios for P&L")

    @validator('positions')
    def validate_positions(cls, v):
        required_fields = {'K', 'T', 'sigma', 'option_type', 'quantity'}
        for i, pos in enumerate(v):
            if not all(field in pos for field in required_fields):
                raise ValueError(f"Position {i} missing required fields: {required_fields}")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "S": 100.0,
                "r": 0.05,
                "positions": [
                    {"K": 100, "T": 0.25, "sigma": 0.2, "option_type": "call", "quantity": 10},
                    {"K": 105, "T": 0.25, "sigma": 0.2, "option_type": "call", "quantity": -5}
                ],
                "price_scenarios": [90, 95, 100, 105, 110]
            }
        }


class RiskMetricsResponse(BaseModel):
    """Response model for portfolio risk metrics."""
    portfolio_value: float = Field(..., description="Current portfolio value")
    portfolio_greeks: Dict[str, float] = Field(..., description="Net portfolio Greeks")
    max_loss: Optional[float] = Field(None, description="Maximum potential loss")
    max_gain: Optional[float] = Field(None, description="Maximum potential gain")
    breakeven_points: List[float] = Field(..., description="Breakeven stock prices")
    scenario_analysis: Optional[List[Dict]] = Field(None, description="P&L scenarios")
    inputs: RiskMetricsRequest = Field(..., description="Input parameters used")