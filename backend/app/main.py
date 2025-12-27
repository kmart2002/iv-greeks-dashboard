"""
FastAPI application for Implied Volatility and Greeks Dashboard.

This application provides RESTful API endpoints for:
- Black-Scholes option pricing
- Implied volatility calculations
- Options Greeks calculations
- Option chain analysis
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from typing import List, Dict, Any
import logging

from .api.routes import router
from .models import black_scholes, implied_volatility, greeks

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="IV & Greeks Dashboard API",
    description="Quantitative finance API for options pricing, implied volatility, and Greeks calculations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "IV & Greeks Dashboard API",
        "version": "1.0.0",
        "description": "Quantitative finance API for options analysis",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "api": "/api/v1"
        },
        "features": [
            "Black-Scholes option pricing",
            "Implied volatility calculation (Newton-Raphson + Bisection)",
            "Options Greeks (Delta, Gamma, Theta, Vega, Rho)",
            "Batch calculations for option chains",
            "Risk analysis tools"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "iv-greeks-api"}

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    """Handle validation errors gracefully."""
    logger.error(f"Validation error: {str(exc)}")
    return JSONResponse(
        status_code=400,
        content={"error": "Validation Error", "detail": str(exc)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unexpected error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"error": "Internal Server Error", "detail": "An unexpected error occurred"}
    )

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )