import React, { useState, useEffect } from 'react';
import { Table, Filter, Download, RefreshCw } from 'lucide-react';
import { OptionsAPI, formatCurrency, formatGreek, formatPercentage } from '../services/api';
import type { OptionChainRequest, OptionChainResponse, OptionChainItem } from '../services/api';

interface OptionChainState {
  params: OptionChainRequest;
  result: OptionChainResponse | null;
  isLoading: boolean;
  error: string | null;
  sortConfig: {
    key: keyof OptionChainItem | null;
    direction: 'ascending' | 'descending';
  };
  filterConfig: {
    moneyness: 'all' | 'ITM' | 'ATM' | 'OTM';
    minVolume: number;
    showOnlyLiquid: boolean;
  };
}

const OptionChainTable: React.FC = () => {
  const [state, setState] = useState<OptionChainState>({
    params: {
      S: 100,
      strikes: Array.from({ length: 21 }, (_, i) => 80 + i * 2), // 80-120 strikes
      T: 0.25,
      r: 0.05,
      sigma: 0.2,
      calculate_iv: true
    },
    result: null,
    isLoading: false,
    error: null,
    sortConfig: { key: null, direction: 'ascending' },
    filterConfig: {
      moneyness: 'all',
      minVolume: 0,
      showOnlyLiquid: true
    }
  });

  const updateParam = (field: keyof OptionChainRequest, value: any) => {
    setState(prev => ({
      ...prev,
      params: { ...prev.params, [field]: value },
      error: null
    }));
  };

  const updateFilter = (field: keyof typeof state.filterConfig, value: any) => {
    setState(prev => ({
      ...prev,
      filterConfig: { ...prev.filterConfig, [field]: value }
    }));
  };

  const generateStrikes = (center: number, count: number = 21, interval: number = 2.5) => {
    const halfCount = Math.floor(count / 2);
    return Array.from({ length: count }, (_, i) => center + (i - halfCount) * interval);
  };

  const fetchOptionChain = async () => {
    setState(prev => ({ ...prev, isLoading: true, error: null }));

    try {
      const result = await OptionsAPI.analyzeOptionChain(state.params);
      setState(prev => ({
        ...prev,
        result,
        isLoading: false
      }));
    } catch (error) {
      setState(prev => ({
        ...prev,
        error: error instanceof Error ? error.message : 'Failed to fetch option chain',
        isLoading: false
      }));
    }
  };

  useEffect(() => {
    fetchOptionChain();
  }, [state.params]);

  const handleSort = (key: keyof OptionChainItem) => {
    setState(prev => ({
      ...prev,
      sortConfig: {
        key,
        direction: prev.sortConfig.key === key && prev.sortConfig.direction === 'ascending' 
          ? 'descending' 
          : 'ascending'
      }
    }));
  };

  const sortedAndFilteredData = React.useMemo(() => {
    if (!state.result) return [];

    let filtered = state.result.option_chain;

    // Apply filters
    if (state.filterConfig.moneyness !== 'all') {
      filtered = filtered.filter(item => item.moneyness === state.filterConfig.moneyness);
    }

    // Apply sorting
    if (state.sortConfig.key) {
      filtered.sort((a, b) => {
        const aVal = a[state.sortConfig.key!];
        const bVal = b[state.sortConfig.key!];
        
        if (aVal < bVal) return state.sortConfig.direction === 'ascending' ? -1 : 1;
        if (aVal > bVal) return state.sortConfig.direction === 'ascending' ? 1 : -1;
        return 0;
      });
    }

    return filtered;
  }, [state.result, state.sortConfig, state.filterConfig]);

  const exportToCSV = () => {
    if (!sortedAndFilteredData.length) return;

    const headers = [
      'Strike', 'Call Price', 'Call Delta', 'Call Gamma', 'Call Theta', 'Call Vega',
      'Put Price', 'Put Delta', 'Put Gamma', 'Put Theta', 'Put Vega', 'Moneyness'
    ];

    const csvData = sortedAndFilteredData.map(item => [
      item.strike,
      item.call_price,
      item.call_greeks.delta,
      item.call_greeks.gamma,
      item.call_greeks.theta,
      item.call_greeks.vega,
      item.put_price,
      item.put_greeks.delta,
      item.put_greeks.gamma,
      item.put_greeks.theta,
      item.put_greeks.vega,
      item.moneyness
    ]);

    const csv = [headers, ...csvData].map(row => row.join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `option_chain_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Header and Controls */}
      <div className="card">
        <div className="card-header">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Table className="w-6 h-6 text-blue-600" />
              <div>
                <h2 className="text-xl font-bold text-gray-900">Option Chain Analysis</h2>
                <p className="text-sm text-gray-600">Complete strike analysis with pricing and Greeks</p>
              </div>
            </div>
            
            <div className="flex gap-2">
              <button
                onClick={fetchOptionChain}
                disabled={state.isLoading}
                className="btn-secondary flex items-center gap-2"
              >
                <RefreshCw className={`w-4 h-4 ${state.isLoading ? 'animate-spin' : ''}`} />
                Refresh
              </button>
              <button
                onClick={exportToCSV}
                disabled={!sortedAndFilteredData.length}
                className="btn-primary flex items-center gap-2"
              >
                <Download className="w-4 h-4" />
                Export CSV
              </button>
            </div>
          </div>
        </div>

        {/* Parameter Controls */}
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4 mb-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Stock Price</label>
            <div className="relative">
              <span className="absolute left-2 top-1/2 transform -translate-y-1/2 text-gray-500 text-sm">$</span>
              <input
                type="number"
                value={state.params.S}
                onChange={(e) => {
                  const newS = parseFloat(e.target.value) || 100;
                  updateParam('S', newS);
                  updateParam('strikes', generateStrikes(newS));
                }}
                className="input-field pl-6 py-1 text-sm"
                step="1"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Time (Years)</label>
            <input
              type="number"
              value={state.params.T}
              onChange={(e) => updateParam('T', parseFloat(e.target.value) || 0)}
              className="input-field py-1 text-sm"
              step="0.01"
              min="0.01"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Rate (%)</label>
            <input
              type="number"
              value={state.params.r * 100}
              onChange={(e) => updateParam('r', (parseFloat(e.target.value) || 0) / 100)}
              className="input-field py-1 text-sm"
              step="0.1"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Vol (%)</label>
            <input
              type="number"
              value={state.params.sigma * 100}
              onChange={(e) => updateParam('sigma', (parseFloat(e.target.value) || 0) / 100)}
              className="input-field py-1 text-sm"
              step="1"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Filter</label>
            <select
              value={state.filterConfig.moneyness}
              onChange={(e) => updateFilter('moneyness', e.target.value)}
              className="input-field py-1 text-sm"
            >
              <option value="all">All Strikes</option>
              <option value="ITM">ITM Only</option>
              <option value="ATM">ATM Only</option>
              <option value="OTM">OTM Only</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Strikes</label>
            <div className="text-sm text-gray-600 py-1">
              {state.params.strikes.length} strikes
            </div>
          </div>
        </div>

        {/* Summary Stats */}
        {state.result && (
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 p-4 bg-gray-50 rounded-lg">
            <div className="text-center">
              <div className="text-sm text-gray-600">Total Strikes</div>
              <div className="text-lg font-semibold text-gray-900">
                {state.result.summary.total_strikes}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-gray-600">Call Volume</div>
              <div className="text-lg font-semibold text-green-600">
                {formatCurrency(state.result.summary.total_call_volume)}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-gray-600">Put Volume</div>
              <div className="text-lg font-semibold text-red-600">
                {formatCurrency(state.result.summary.total_put_volume)}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-gray-600">Put/Call Ratio</div>
              <div className="text-lg font-semibold text-blue-600">
                {state.result.summary.put_call_ratio.toFixed(2)}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-gray-600">Days to Exp</div>
              <div className="text-lg font-semibold text-gray-900">
                {state.result.summary.expiration_days}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Loading and Error States */}
      {state.isLoading && (
        <div className="flex items-center justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          <span className="ml-2">Loading option chain...</span>
        </div>
      )}

      {state.error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">Error: {state.error}</p>
        </div>
      )}

      {/* Option Chain Table */}
      {!state.isLoading && !state.error && sortedAndFilteredData.length > 0 && (
        <div className="card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th 
                    className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={() => handleSort('strike')}
                  >
                    Strike {state.sortConfig.key === 'strike' && (
                      <span className="ml-1">
                        {state.sortConfig.direction === 'ascending' ? '↑' : '↓'}
                      </span>
                    )}
                  </th>
                  <th className="px-4 py-3 text-center text-xs font-medium text-green-700 uppercase tracking-wider bg-green-50" colSpan={5}>
                    Calls
                  </th>
                  <th className="px-4 py-3 text-center text-red-700 uppercase tracking-wider bg-red-50" colSpan={5}>
                    Puts
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Moneyness
                  </th>
                </tr>
                <tr>
                  <th className="px-4 py-2"></th>
                  <th 
                    className="px-4 py-2 text-xs text-green-700 cursor-pointer hover:bg-green-100"
                    onClick={() => handleSort('call_price')}
                  >
                    Price
                  </th>
                  <th 
                    className="px-4 py-2 text-xs text-green-700 cursor-pointer hover:bg-green-100"
                    onClick={() => handleSort('call_greeks' as any)}
                  >
                    Delta
                  </th>
                  <th className="px-4 py-2 text-xs text-green-700">Gamma</th>
                  <th className="px-4 py-2 text-xs text-green-700">Theta</th>
                  <th className="px-4 py-2 text-xs text-green-700">Vega</th>
                  <th 
                    className="px-4 py-2 text-xs text-red-700 cursor-pointer hover:bg-red-100"
                    onClick={() => handleSort('put_price')}
                  >
                    Price
                  </th>
                  <th className="px-4 py-2 text-xs text-red-700">Delta</th>
                  <th className="px-4 py-2 text-xs text-red-700">Gamma</th>
                  <th className="px-4 py-2 text-xs text-red-700">Theta</th>
                  <th className="px-4 py-2 text-xs text-red-700">Vega</th>
                  <th className="px-4 py-2"></th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {sortedAndFilteredData.map((item) => {
                  const isATM = Math.abs(item.strike - state.params.S) < state.params.S * 0.02;
                  const rowClass = isATM ? 'bg-yellow-50' : '';
                  
                  return (
                    <tr key={item.strike} className={`hover:bg-gray-50 ${rowClass}`}>
                      <td className="px-4 py-3 text-sm font-medium text-gray-900">
                        {formatCurrency(item.strike)}
                        {isATM && <span className="ml-2 text-xs text-yellow-600">(ATM)</span>}
                      </td>
                      
                      {/* Call Options */}
                      <td className="px-4 py-3 text-sm text-green-700 font-medium">
                        {formatCurrency(item.call_price)}
                      </td>
                      <td className="px-4 py-3 text-sm text-green-600">
                        {formatGreek(item.call_greeks.delta, 3)}
                      </td>
                      <td className="px-4 py-3 text-sm text-green-600">
                        {formatGreek(item.call_greeks.gamma, 4)}
                      </td>
                      <td className="px-4 py-3 text-sm text-green-600">
                        {formatGreek(item.call_greeks.theta, 3)}
                      </td>
                      <td className="px-4 py-3 text-sm text-green-600">
                        {formatGreek(item.call_greeks.vega, 2)}
                      </td>

                      {/* Put Options */}
                      <td className="px-4 py-3 text-sm text-red-700 font-medium">
                        {formatCurrency(item.put_price)}
                      </td>
                      <td className="px-4 py-3 text-sm text-red-600">
                        {formatGreek(item.put_greeks.delta, 3)}
                      </td>
                      <td className="px-4 py-3 text-sm text-red-600">
                        {formatGreek(item.put_greeks.gamma, 4)}
                      </td>
                      <td className="px-4 py-3 text-sm text-red-600">
                        {formatGreek(item.put_greeks.theta, 3)}
                      </td>
                      <td className="px-4 py-3 text-sm text-red-600">
                        {formatGreek(item.put_greeks.vega, 2)}
                      </td>

                      <td className="px-4 py-3 text-sm">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          item.moneyness === 'ITM' ? 'bg-green-100 text-green-800' :
                          item.moneyness === 'OTM' ? 'bg-red-100 text-red-800' :
                          'bg-gray-100 text-gray-800'
                        }`}>
                          {item.moneyness}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          {sortedAndFilteredData.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No data matches the current filter criteria
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default OptionChainTable;