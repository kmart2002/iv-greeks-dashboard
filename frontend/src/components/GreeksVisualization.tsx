import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';
import { TrendingUp, Activity, Clock, Zap, DollarSign } from 'lucide-react';
import { OptionsAPI, formatGreek, formatCurrency, formatPercentage } from '../services/api';
import type { GreeksRequest, GreeksResponse } from '../services/api';

interface VisualizationState {
  baseParams: GreeksRequest;
  spotRange: number[];
  timeRange: number[];
  volRange: number[];
  deltaData: any[];
  gammaData: any[];
  thetaData: any[];
  vegaData: any[];
  rhoData: any[];
  isLoading: boolean;
  error: string | null;
}

const GreeksVisualization: React.FC = () => {
  const [state, setState] = useState<VisualizationState>({
    baseParams: {
      S: 100,
      K: 100,
      T: 0.25,
      r: 0.05,
      sigma: 0.2,
      option_type: 'call'
    },
    spotRange: [],
    timeRange: [],
    volRange: [],
    deltaData: [],
    gammaData: [],
    thetaData: [],
    vegaData: [],
    rhoData: [],
    isLoading: false,
    error: null
  });

  const updateParam = (field: keyof GreeksRequest, value: any) => {
    setState(prev => ({
      ...prev,
      baseParams: { ...prev.baseParams, [field]: value },
      error: null
    }));
  };

  const generateVisualizationData = async () => {
    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const { S, K, T, r, sigma, option_type } = state.baseParams;

      // Generate ranges for visualization
      const spotRange = Array.from({ length: 21 }, (_, i) => S * (0.7 + i * 0.03));
      const timeRange = Array.from({ length: 11 }, (_, i) => T * (0.1 + i * 0.1));
      const volRange = Array.from({ length: 11 }, (_, i) => 0.1 + i * 0.05);

      // Calculate Greeks across spot price range
      const deltaPromises = spotRange.map(spot => 
        OptionsAPI.calculateGreeks({ S: spot, K, T, r, sigma, option_type })
      );
      const deltaResults = await Promise.all(deltaPromises);
      const deltaData = deltaResults.map((result, i) => ({
        spot: spotRange[i],
        delta: result.delta,
        gamma: result.gamma,
        theta: result.theta,
        vega: result.vega,
        rho: result.rho
      }));

      // Calculate Greeks across time range
      const timePromises = timeRange.map(time => 
        OptionsAPI.calculateGreeks({ S, K, T: time, r, sigma, option_type })
      );
      const timeResults = await Promise.all(timePromises);
      const thetaData = timeResults.map((result, i) => ({
        time: timeRange[i],
        days: Math.round(timeRange[i] * 365),
        theta: result.theta,
        gamma: result.gamma,
        vega: result.vega
      }));

      // Calculate Greeks across volatility range
      const volPromises = volRange.map(vol => 
        OptionsAPI.calculateGreeks({ S, K, T, r, sigma: vol, option_type })
      );
      const volResults = await Promise.all(volPromises);
      const vegaData = volResults.map((result, i) => ({
        volatility: volRange[i] * 100,
        vega: result.vega,
        gamma: result.gamma,
        theta: result.theta
      }));

      setState(prev => ({
        ...prev,
        spotRange,
        timeRange,
        volRange,
        deltaData,
        gammaData: deltaData,
        thetaData,
        vegaData,
        rhoData: deltaData,
        isLoading: false
      }));

    } catch (error) {
      setState(prev => ({
        ...prev,
        error: error instanceof Error ? error.message : 'Failed to generate visualization data',
        isLoading: false
      }));
    }
  };

  useEffect(() => {
    generateVisualizationData();
  }, [state.baseParams]);

  const CustomTooltip = ({ active, payload, label, labelKey }: any) => {
    if (active && payload && payload.length) {
      const formatLabel = (key: string, value: number) => {
        switch (key) {
          case 'spot': return `Spot: ${formatCurrency(value)}`;
          case 'time': return `Time: ${value.toFixed(3)} years (${Math.round(value * 365)} days)`;
          case 'volatility': return `Volatility: ${value.toFixed(1)}%`;
          case 'days': return `Days: ${value}`;
          default: return `${key}: ${value}`;
        }
      };

      return (
        <div className="bg-white border border-gray-200 rounded-lg shadow-md p-3">
          <p className="font-medium text-gray-900">
            {formatLabel(labelKey || 'value', label)}
          </p>
          {payload.map((entry: any, index: number) => (
            <p key={index} style={{ color: entry.color }} className="text-sm">
              {entry.dataKey}: {formatGreek(entry.value)}
            </p>
          ))}
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="card">
        <div className="card-header">
          <div className="flex items-center gap-3">
            <Activity className="w-6 h-6 text-blue-600" />
            <div>
              <h2 className="text-xl font-bold text-gray-900">Greeks Visualization Dashboard</h2>
              <p className="text-sm text-gray-600">Interactive analysis of option sensitivities</p>
            </div>
          </div>
        </div>

        {/* Parameter Controls */}
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Stock Price</label>
            <div className="relative">
              <span className="absolute left-2 top-1/2 transform -translate-y-1/2 text-gray-500 text-sm">$</span>
              <input
                type="number"
                value={state.baseParams.S}
                onChange={(e) => updateParam('S', parseFloat(e.target.value) || 0)}
                className="input-field pl-6 py-1 text-sm"
                step="1"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Strike</label>
            <div className="relative">
              <span className="absolute left-2 top-1/2 transform -translate-y-1/2 text-gray-500 text-sm">$</span>
              <input
                type="number"
                value={state.baseParams.K}
                onChange={(e) => updateParam('K', parseFloat(e.target.value) || 0)}
                className="input-field pl-6 py-1 text-sm"
                step="1"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Time (Years)</label>
            <input
              type="number"
              value={state.baseParams.T}
              onChange={(e) => updateParam('T', parseFloat(e.target.value) || 0)}
              className="input-field py-1 text-sm"
              step="0.01"
              min="0.01"
              max="5"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Rate (%)</label>
            <input
              type="number"
              value={state.baseParams.r * 100}
              onChange={(e) => updateParam('r', (parseFloat(e.target.value) || 0) / 100)}
              className="input-field py-1 text-sm"
              step="0.1"
              min="0"
              max="20"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Vol (%)</label>
            <input
              type="number"
              value={state.baseParams.sigma * 100}
              onChange={(e) => updateParam('sigma', (parseFloat(e.target.value) || 0) / 100)}
              className="input-field py-1 text-sm"
              step="1"
              min="1"
              max="200"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Type</label>
            <select
              value={state.baseParams.option_type}
              onChange={(e) => updateParam('option_type', e.target.value as 'call' | 'put')}
              className="input-field py-1 text-sm"
            >
              <option value="call">Call</option>
              <option value="put">Put</option>
            </select>
          </div>
        </div>
      </div>

      {state.isLoading && (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span className="ml-2">Generating visualizations...</span>
        </div>
      )}

      {state.error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">Error: {state.error}</p>
        </div>
      )}

      {!state.isLoading && !state.error && state.deltaData.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Delta vs Spot Price */}
          <div className="card">
            <div className="card-header">
              <div className="flex items-center gap-2">
                <TrendingUp className="w-5 h-5 text-green-600" />
                <h3 className="text-lg font-semibold text-gray-900">Delta vs Spot Price</h3>
              </div>
              <p className="text-sm text-gray-600">Price sensitivity across spot range</p>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={state.deltaData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="spot" 
                  tickFormatter={(value) => `$${value.toFixed(0)}`}
                />
                <YAxis tickFormatter={(value) => value.toFixed(3)} />
                <Tooltip content={<CustomTooltip labelKey="spot" />} />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="delta" 
                  stroke="#16a34a" 
                  strokeWidth={2}
                  dot={{ fill: '#16a34a', strokeWidth: 2, r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Gamma vs Spot Price */}
          <div className="card">
            <div className="card-header">
              <div className="flex items-center gap-2">
                <Activity className="w-5 h-5 text-blue-600" />
                <h3 className="text-lg font-semibold text-gray-900">Gamma vs Spot Price</h3>
              </div>
              <p className="text-sm text-gray-600">Convexity across spot range</p>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={state.gammaData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="spot" 
                  tickFormatter={(value) => `$${value.toFixed(0)}`}
                />
                <YAxis tickFormatter={(value) => value.toFixed(4)} />
                <Tooltip content={<CustomTooltip labelKey="spot" />} />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="gamma" 
                  stroke="#2563eb" 
                  strokeWidth={2}
                  dot={{ fill: '#2563eb', strokeWidth: 2, r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Theta vs Time */}
          <div className="card">
            <div className="card-header">
              <div className="flex items-center gap-2">
                <Clock className="w-5 h-5 text-red-600" />
                <h3 className="text-lg font-semibold text-gray-900">Theta vs Time to Expiration</h3>
              </div>
              <p className="text-sm text-gray-600">Time decay acceleration</p>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={state.thetaData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="days" 
                  tickFormatter={(value) => `${value}d`}
                />
                <YAxis tickFormatter={(value) => value.toFixed(3)} />
                <Tooltip content={<CustomTooltip labelKey="days" />} />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="theta" 
                  stroke="#dc2626" 
                  strokeWidth={2}
                  dot={{ fill: '#dc2626', strokeWidth: 2, r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Vega vs Volatility */}
          <div className="card">
            <div className="card-header">
              <div className="flex items-center gap-2">
                <Zap className="w-5 h-5 text-purple-600" />
                <h3 className="text-lg font-semibold text-gray-900">Vega vs Volatility</h3>
              </div>
              <p className="text-sm text-gray-600">Volatility sensitivity</p>
            </div>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={state.vegaData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis 
                  dataKey="volatility" 
                  tickFormatter={(value) => `${value.toFixed(0)}%`}
                />
                <YAxis tickFormatter={(value) => value.toFixed(2)} />
                <Tooltip content={<CustomTooltip labelKey="volatility" />} />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="vega" 
                  stroke="#9333ea" 
                  strokeWidth={2}
                  dot={{ fill: '#9333ea', strokeWidth: 2, r: 3 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Greeks Summary Bar Chart */}
          <div className="card lg:col-span-2">
            <div className="card-header">
              <div className="flex items-center gap-2">
                <DollarSign className="w-5 h-5 text-gray-600" />
                <h3 className="text-lg font-semibold text-gray-900">Current Greeks Summary</h3>
              </div>
              <p className="text-sm text-gray-600">At current market parameters</p>
            </div>
            {state.deltaData.length > 0 && (
              <div className="grid grid-cols-5 gap-4 mb-6">
                {Object.entries({
                  Delta: state.deltaData.find(d => Math.abs(d.spot - state.baseParams.S) < 1)?.delta || 0,
                  Gamma: state.deltaData.find(d => Math.abs(d.spot - state.baseParams.S) < 1)?.gamma || 0,
                  Theta: state.deltaData.find(d => Math.abs(d.spot - state.baseParams.S) < 1)?.theta || 0,
                  Vega: state.deltaData.find(d => Math.abs(d.spot - state.baseParams.S) < 1)?.vega || 0,
                  Rho: state.deltaData.find(d => Math.abs(d.spot - state.baseParams.S) < 1)?.rho || 0
                }).map(([greek, value]) => (
                  <div key={greek} className="bg-gray-50 rounded-lg p-4 text-center">
                    <div className="text-sm font-medium text-gray-600">{greek}</div>
                    <div className={`text-xl font-bold mt-1 ${
                      greek === 'Delta' ? (value > 0 ? 'text-green-600' : 'text-red-600') :
                      greek === 'Gamma' ? 'text-blue-600' :
                      greek === 'Theta' ? 'text-red-600' :
                      greek === 'Vega' ? 'text-purple-600' : 'text-gray-600'
                    }`}>
                      {formatGreek(value)}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default GreeksVisualization;