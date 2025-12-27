import React, { useState, useEffect } from 'react';
import { Calculator, TrendingUp, TrendingDown } from 'lucide-react';
import { OptionsAPI, formatCurrency, formatPercentage, formatGreek } from '../services/api';
import type { OptionPricingRequest, OptionPricingResponse, GreeksResponse } from '../services/api';

interface CalculatorState extends OptionPricingRequest {
  isLoading: boolean;
  result: OptionPricingResponse | null;
  greeks: GreeksResponse | null;
  error: string | null;
}

const OptionPricingCalculator: React.FC = () => {
  const [state, setState] = useState<CalculatorState>({
    S: 100,
    K: 100,
    T: 0.25,
    r: 0.05,
    sigma: 0.2,
    option_type: 'call',
    isLoading: false,
    result: null,
    greeks: null,
    error: null,
  });

  const updateField = (field: keyof OptionPricingRequest, value: any) => {
    setState(prev => ({ ...prev, [field]: value, error: null }));
  };

  const calculatePricing = async () => {
    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const pricingRequest: OptionPricingRequest = {
        S: state.S,
        K: state.K,
        T: state.T,
        r: state.r,
        sigma: state.sigma,
        option_type: state.option_type,
      };

      // Get both pricing and Greeks
      const [pricingResult, greeksResult] = await Promise.all([
        OptionsAPI.calculateOptionPrice(pricingRequest),
        OptionsAPI.calculateGreeks(pricingRequest),
      ]);

      setState(prev => ({
        ...prev,
        result: pricingResult,
        greeks: greeksResult,
        isLoading: false,
      }));
    } catch (error) {
      setState(prev => ({
        ...prev,
        error: error instanceof Error ? error.message : 'Failed to calculate option price',
        isLoading: false,
      }));
    }
  };

  // Auto-calculate when inputs change
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      calculatePricing();
    }, 500); // Debounce for 500ms

    return () => clearTimeout(timeoutId);
  }, [state.S, state.K, state.T, state.r, state.sigma, state.option_type]);

  const getMoneyness = () => {
    if (state.S > state.K * 1.02) return { text: 'ITM', class: 'text-green-600 bg-green-100' };
    if (state.S < state.K * 0.98) return { text: 'OTM', class: 'text-red-600 bg-red-100' };
    return { text: 'ATM', class: 'text-gray-600 bg-gray-100' };
  };

  const moneyness = getMoneyness();

  return (
    <div className="card">
      <div className="card-header">
        <div className="flex items-center gap-3">
          <Calculator className="w-6 h-6 text-blue-600" />
          <div>
            <h2 className="text-xl font-bold text-gray-900">Option Pricing Calculator</h2>
            <p className="text-sm text-gray-600">Black-Scholes European option pricing with live Greeks</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Section */}
        <div className="space-y-6">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Parameters</h3>
          
          {/* Stock Price */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Stock Price (S)
            </label>
            <div className="relative">
              <span className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500">$</span>
              <input
                type="number"
                value={state.S}
                onChange={(e) => updateField('S', parseFloat(e.target.value) || 0)}
                className="input-field pl-8"
                step="0.01"
                min="0"
              />
            </div>
          </div>

          {/* Strike Price */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Strike Price (K)
            </label>
            <div className="relative">
              <span className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500">$</span>
              <input
                type="number"
                value={state.K}
                onChange={(e) => updateField('K', parseFloat(e.target.value) || 0)}
                className="input-field pl-8"
                step="0.01"
                min="0"
              />
            </div>
          </div>

          {/* Time to Expiration */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Time to Expiration (Years)
            </label>
            <input
              type="number"
              value={state.T}
              onChange={(e) => updateField('T', parseFloat(e.target.value) || 0)}
              className="input-field"
              step="0.01"
              min="0"
            />
            <p className="text-xs text-gray-500 mt-1">
              {state.T && `≈ ${Math.round(state.T * 365)} days`}
            </p>
          </div>

          {/* Risk-free Rate */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Risk-free Rate
            </label>
            <div className="relative">
              <input
                type="number"
                value={state.r}
                onChange={(e) => updateField('r', parseFloat(e.target.value) || 0)}
                className="input-field pr-8"
                step="0.001"
                min="0"
                max="1"
              />
              <span className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500">%</span>
            </div>
            <p className="text-xs text-gray-500 mt-1">{formatPercentage(state.r)} annual rate</p>
          </div>

          {/* Volatility */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Volatility (σ)
            </label>
            <div className="relative">
              <input
                type="number"
                value={state.sigma}
                onChange={(e) => updateField('sigma', parseFloat(e.target.value) || 0)}
                className="input-field pr-8"
                step="0.01"
                min="0"
                max="5"
              />
              <span className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-500">%</span>
            </div>
            <p className="text-xs text-gray-500 mt-1">{formatPercentage(state.sigma)} annual volatility</p>
          </div>

          {/* Option Type */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Option Type</label>
            <div className="flex gap-4">
              <label className="flex items-center">
                <input
                  type="radio"
                  value="call"
                  checked={state.option_type === 'call'}
                  onChange={(e) => updateField('option_type', e.target.value as 'call' | 'put')}
                  className="mr-2"
                />
                <TrendingUp className="w-4 h-4 text-green-600 mr-1" />
                Call
              </label>
              <label className="flex items-center">
                <input
                  type="radio"
                  value="put"
                  checked={state.option_type === 'put'}
                  onChange={(e) => updateField('option_type', e.target.value as 'call' | 'put')}
                  className="mr-2"
                />
                <TrendingDown className="w-4 h-4 text-red-600 mr-1" />
                Put
              </label>
            </div>
          </div>
        </div>

        {/* Results Section */}
        <div className="space-y-6">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Results</h3>

          {state.isLoading && (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <span className="ml-2">Calculating...</span>
            </div>
          )}

          {state.error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-800">Error: {state.error}</p>
            </div>
          )}

          {state.result && !state.isLoading && (
            <>
              {/* Option Price */}
              <div className="metric-card">
                <div className="flex items-center justify-between">
                  <h4 className="text-lg font-semibold text-gray-900">Option Price</h4>
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${moneyness.class}`}>
                    {moneyness.text}
                  </span>
                </div>
                <div className="mt-2">
                  <span className="text-3xl font-bold text-blue-600">
                    {formatCurrency(state.result.price)}
                  </span>
                </div>
                <p className="text-sm text-gray-600 mt-1">
                  {state.option_type.charAt(0).toUpperCase() + state.option_type.slice(1)} option theoretical value
                </p>
              </div>

              {/* Greeks */}
              {state.greeks && (
                <div className="space-y-4">
                  <h4 className="text-lg font-semibold text-gray-900">Greeks Analysis</h4>
                  
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    {/* Delta */}
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-gray-700">Delta (Δ)</span>
                        <span className={`text-sm font-medium ${
                          state.greeks.delta > 0 ? 'text-green-600' : 'text-red-600'
                        }`}>
                          {formatGreek(state.greeks.delta)}
                        </span>
                      </div>
                      <p className="text-xs text-gray-600">Price sensitivity per $1 move</p>
                    </div>

                    {/* Gamma */}
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-gray-700">Gamma (Γ)</span>
                        <span className="text-sm font-medium text-blue-600">
                          {formatGreek(state.greeks.gamma)}
                        </span>
                      </div>
                      <p className="text-xs text-gray-600">Delta change per $1 move</p>
                    </div>

                    {/* Theta */}
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-gray-700">Theta (Θ)</span>
                        <span className={`text-sm font-medium ${
                          state.greeks.theta < 0 ? 'text-red-600' : 'text-green-600'
                        }`}>
                          {formatGreek(state.greeks.theta)}
                        </span>
                      </div>
                      <p className="text-xs text-gray-600">Daily time decay</p>
                    </div>

                    {/* Vega */}
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-gray-700">Vega (ν)</span>
                        <span className="text-sm font-medium text-purple-600">
                          {formatGreek(state.greeks.vega)}
                        </span>
                      </div>
                      <p className="text-xs text-gray-600">Price change per 1% vol</p>
                    </div>
                  </div>

                  {/* Rho */}
                  <div className="bg-white border border-gray-200 rounded-lg p-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className="font-medium text-gray-700">Rho (ρ)</span>
                      <span className={`text-sm font-medium ${
                        state.greeks.rho > 0 ? 'text-green-600' : 'text-red-600'
                      }`}>
                        {formatGreek(state.greeks.rho)}
                      </span>
                    </div>
                    <p className="text-xs text-gray-600">Price change per 1% rate change</p>
                  </div>
                </div>
              )}

              {/* Interpretation */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h4 className="font-medium text-blue-900 mb-2">Quick Interpretation</h4>
                <ul className="text-sm text-blue-800 space-y-1">
                  {state.greeks && (
                    <>
                      <li>• If stock moves up $1, option price changes by ${formatGreek(state.greeks.delta, 2)}</li>
                      <li>• Daily time decay: ${Math.abs(state.greeks.theta).toFixed(3)}</li>
                      <li>• If volatility increases 1%, price changes by ${formatGreek(state.greeks.vega, 2)}</li>
                      <li>• {Math.abs(state.greeks.delta * 100).toFixed(0)}% chance of finishing in-the-money</li>
                    </>
                  )}
                </ul>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default OptionPricingCalculator;