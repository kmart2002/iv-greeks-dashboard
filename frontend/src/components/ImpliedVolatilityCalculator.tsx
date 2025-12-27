import React, { useState, useEffect } from 'react';
import { Search, TrendingUp, AlertCircle, CheckCircle, Target } from 'lucide-react';
import { OptionsAPI, formatCurrency, formatPercentage } from '../services/api';
import type { ImpliedVolatilityRequest, ImpliedVolatilityResponse } from '../services/api';

interface IVCalculatorState extends Omit<ImpliedVolatilityRequest, 'initial_guess' | 'tolerance'> {
  isLoading: boolean;
  result: ImpliedVolatilityResponse | null;
  error: string | null;
  historicalComparison: number[];
  marketContext: {
    percentile: number;
    rating: 'low' | 'normal' | 'high' | 'extreme';
    description: string;
  } | null;
}

const ImpliedVolatilityCalculator: React.FC = () => {
  const [state, setState] = useState<IVCalculatorState>({
    option_price: 5.0,
    S: 100,
    K: 100,
    T: 0.25,
    r: 0.05,
    option_type: 'call',
    isLoading: false,
    result: null,
    error: null,
    historicalComparison: [15, 18, 22, 25, 30, 35, 28, 24, 20, 16], // Mock historical IV data
    marketContext: null
  });

  const updateField = (field: keyof ImpliedVolatilityRequest, value: any) => {
    setState(prev => ({ ...prev, [field]: value, error: null }));
  };

  const calculateImpliedVolatility = async () => {
    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const request: ImpliedVolatilityRequest = {
        option_price: state.option_price,
        S: state.S,
        K: state.K,
        T: state.T,
        r: state.r,
        option_type: state.option_type,
        initial_guess: 0.25, // 25% starting guess
        tolerance: 1e-6
      };

      const result = await OptionsAPI.calculateImpliedVolatility(request);
      
      // Calculate market context
      let marketContext = null;
      if (result.implied_volatility !== null) {
        const iv = result.implied_volatility * 100;
        const avgHistorical = state.historicalComparison.reduce((a, b) => a + b, 0) / state.historicalComparison.length;
        const percentile = ((iv - Math.min(...state.historicalComparison)) / 
                           (Math.max(...state.historicalComparison) - Math.min(...state.historicalComparison))) * 100;
        
        let rating: 'low' | 'normal' | 'high' | 'extreme' = 'normal';
        let description = '';
        
        if (percentile < 20) {
          rating = 'low';
          description = 'Below normal volatility levels - consider buying options';
        } else if (percentile > 80) {
          rating = 'extreme';
          description = 'Extremely high volatility - consider selling premium';
        } else if (percentile > 60) {
          rating = 'high';
          description = 'Above average volatility - exercise caution';
        } else {
          rating = 'normal';
          description = 'Normal volatility range for this underlying';
        }
        
        marketContext = { percentile, rating, description };
      }

      setState(prev => ({
        ...prev,
        result,
        marketContext,
        isLoading: false
      }));

    } catch (error) {
      setState(prev => ({
        ...prev,
        error: error instanceof Error ? error.message : 'Failed to calculate implied volatility',
        isLoading: false
      }));
    }
  };

  // Auto-calculate when inputs change
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      calculateImpliedVolatility();
    }, 500);

    return () => clearTimeout(timeoutId);
  }, [state.option_price, state.S, state.K, state.T, state.r, state.option_type]);

  const getIntrinsicValue = () => {
    if (state.option_type === 'call') {
      return Math.max(state.S - state.K, 0);
    } else {
      return Math.max(state.K - state.S, 0);
    }
  };

  const getTimeValue = () => {
    return state.option_price - getIntrinsicValue();
  };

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
          <Search className="w-6 h-6 text-blue-600" />
          <div>
            <h2 className="text-xl font-bold text-gray-900">Implied Volatility Calculator</h2>
            <p className="text-sm text-gray-600">Extract market's volatility expectations from option prices</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Section */}
        <div className="space-y-6">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Market Data</h3>
          
          {/* Option Price */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Market Option Price
            </label>
            <div className="relative">
              <span className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-500">$</span>
              <input
                type="number"
                value={state.option_price}
                onChange={(e) => updateField('option_price', parseFloat(e.target.value) || 0)}
                className="input-field pl-8"
                step="0.01"
                min="0"
              />
            </div>
          </div>

          {/* Stock Price */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Current Stock Price (S)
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
              min="0.001"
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
                <TrendingUp className="w-4 h-4 text-red-600 mr-1 transform rotate-180" />
                Put
              </label>
            </div>
          </div>
        </div>

        {/* Results Section */}
        <div className="space-y-6">
          <h3 className="text-lg font-semibold text-gray-900 border-b pb-2">Analysis Results</h3>

          {state.isLoading && (
            <div className="flex items-center justify-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
              <span className="ml-2">Calculating implied volatility...</span>
            </div>
          )}

          {state.error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex items-center gap-2">
                <AlertCircle className="w-5 h-5 text-red-600" />
                <p className="text-red-800">Error: {state.error}</p>
              </div>
            </div>
          )}

          {state.result && !state.isLoading && (
            <>
              {/* Implied Volatility Result */}
              <div className="metric-card">
                <div className="flex items-center justify-between">
                  <h4 className="text-lg font-semibold text-gray-900">Implied Volatility</h4>
                  <div className="flex items-center gap-2">
                    {state.result.converged ? (
                      <CheckCircle className="w-5 h-5 text-green-600" />
                    ) : (
                      <AlertCircle className="w-5 h-5 text-red-600" />
                    )}
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${moneyness.class}`}>
                      {moneyness.text}
                    </span>
                  </div>
                </div>
                
                {state.result.implied_volatility !== null ? (
                  <div className="mt-2">
                    <span className="text-3xl font-bold text-blue-600">
                      {formatPercentage(state.result.implied_volatility)}
                    </span>
                    <p className="text-sm text-gray-600 mt-1">
                      Calculated using {state.result.method_used} method
                    </p>
                  </div>
                ) : (
                  <div className="mt-2">
                    <span className="text-xl text-red-600 font-semibold">No Solution Found</span>
                    <p className="text-sm text-gray-600 mt-1">
                      Option price may be below intrinsic value or other constraints violated
                    </p>
                  </div>
                )}
              </div>

              {/* Option Breakdown */}
              <div className="bg-white border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold text-gray-900 mb-3">Option Value Breakdown</h4>
                <div className="space-y-2">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Market Price:</span>
                    <span className="font-medium">{formatCurrency(state.option_price)}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Intrinsic Value:</span>
                    <span className="font-medium">{formatCurrency(getIntrinsicValue())}</span>
                  </div>
                  <div className="flex justify-between border-t pt-2">
                    <span className="text-gray-600">Time Value:</span>
                    <span className={`font-medium ${getTimeValue() >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {formatCurrency(getTimeValue())}
                    </span>
                  </div>
                </div>
              </div>

              {/* Market Context */}
              {state.marketContext && state.result.implied_volatility !== null && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Target className="w-5 h-5 text-blue-600" />
                    <h4 className="font-semibold text-blue-900">Market Context</h4>
                  </div>
                  
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-blue-800">Historical Percentile:</span>
                      <span className={`font-medium px-2 py-1 rounded text-sm ${
                        state.marketContext.rating === 'low' ? 'bg-green-100 text-green-800' :
                        state.marketContext.rating === 'high' ? 'bg-orange-100 text-orange-800' :
                        state.marketContext.rating === 'extreme' ? 'bg-red-100 text-red-800' :
                        'bg-blue-100 text-blue-800'
                      }`}>
                        {state.marketContext.percentile.toFixed(0)}th percentile
                      </span>
                    </div>
                    
                    <div className="text-sm text-blue-800">
                      <strong>Trading Signal:</strong> {state.marketContext.description}
                    </div>
                    
                    {/* Historical Volatility Range */}
                    <div className="mt-3">
                      <div className="text-sm text-blue-800 mb-1">Recent volatility range:</div>
                      <div className="flex justify-between text-xs text-blue-600">
                        <span>Low: {Math.min(...state.historicalComparison)}%</span>
                        <span>Avg: {(state.historicalComparison.reduce((a, b) => a + b, 0) / state.historicalComparison.length).toFixed(1)}%</span>
                        <span>High: {Math.max(...state.historicalComparison)}%</span>
                      </div>
                      <div className="w-full bg-blue-200 rounded-full h-2 mt-1">
                        <div 
                          className="bg-blue-600 h-2 rounded-full" 
                          style={{ 
                            width: `${state.marketContext.percentile}%`,
                            minWidth: '4px'
                          }}
                        ></div>
                      </div>
                    </div>
                  </div>
                </div>
              )}

              {/* Calculation Details */}
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                <h4 className="font-medium text-gray-900 mb-2">Calculation Details</h4>
                <div className="text-sm text-gray-600 space-y-1">
                  <p>• Convergence: {state.result.converged ? 'Successful' : 'Failed'}</p>
                  <p>• Method: {state.result.method_used}</p>
                  <p>• Tolerance: 0.0001% (1e-6)</p>
                  {state.result.implied_volatility && (
                    <p>• Annualized volatility: {formatPercentage(state.result.implied_volatility)}</p>
                  )}
                </div>
              </div>
            </>
          )}
        </div>
      </div>
    </div>
  );
};

export default ImpliedVolatilityCalculator;