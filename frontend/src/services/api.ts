import axios from 'axios';

// API Configuration
const API_BASE_URL = 'http://localhost:8000/api/v1';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`, config.data);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`API Response: ${response.status}`, response.data);
    return response;
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Type definitions
export interface OptionPricingRequest {
  S: number;
  K: number;
  T: number;
  r: number;
  sigma: number;
  option_type: 'call' | 'put';
}

export interface OptionPricingResponse {
  price: number;
  inputs: OptionPricingRequest;
}

export interface GreeksRequest {
  S: number;
  K: number;
  T: number;
  r: number;
  sigma: number;
  option_type: 'call' | 'put';
}

export interface GreeksResponse {
  delta: number;
  gamma: number;
  theta: number;
  vega: number;
  rho: number;
  inputs: GreeksRequest;
}

export interface ImpliedVolatilityRequest {
  option_price: number;
  S: number;
  K: number;
  T: number;
  r: number;
  option_type: 'call' | 'put';
  initial_guess?: number;
  tolerance?: number;
}

export interface ImpliedVolatilityResponse {
  implied_volatility: number | null;
  converged: boolean;
  method_used: string;
  inputs: ImpliedVolatilityRequest;
}

export interface OptionChainRequest {
  S: number;
  strikes: number[];
  T: number;
  r: number;
  sigma: number;
  calculate_iv?: boolean;
}

export interface OptionChainItem {
  strike: number;
  call_price: number;
  put_price: number;
  call_greeks: {
    delta: number;
    gamma: number;
    theta: number;
    vega: number;
    rho: number;
  };
  put_greeks: {
    delta: number;
    gamma: number;
    theta: number;
    vega: number;
    rho: number;
  };
  call_iv?: number;
  put_iv?: number;
  moneyness: string;
}

export interface OptionChainResponse {
  option_chain: OptionChainItem[];
  inputs: OptionChainRequest;
  summary: {
    total_strikes: number;
    total_call_volume: number;
    total_put_volume: number;
    put_call_ratio: number;
    spot_price: number;
    expiration_days: number;
  };
}

export interface BatchPricingRequest {
  S: number;
  r: number;
  options: Array<{
    K: number;
    T: number;
    sigma: number;
    option_type: 'call' | 'put';
  }>;
}

export interface BatchPricingResponse {
  results: Array<{
    K: number;
    T: number;
    sigma: number;
    option_type: string;
    price: number;
    greeks: {
      delta: number;
      gamma: number;
      theta: number;
      vega: number;
      rho: number;
    };
  }>;
  inputs: BatchPricingRequest;
  summary: {
    total_options: number;
    total_value: number;
    average_price: number;
  };
}

export interface RiskMetricsRequest {
  positions: Array<{
    K: number;
    T: number;
    sigma: number;
    option_type: 'call' | 'put';
    quantity: number;
  }>;
  S: number;
  r: number;
  price_scenarios?: number[];
}

export interface RiskMetricsResponse {
  portfolio_value: number;
  portfolio_greeks: {
    delta: number;
    gamma: number;
    theta: number;
    vega: number;
    rho: number;
  };
  max_loss?: number;
  max_gain?: number;
  breakeven_points: number[];
  scenario_analysis?: Array<{
    price: number;
    portfolio_value: number;
    pnl: number;
    pnl_percent: number;
  }>;
  inputs: RiskMetricsRequest;
}

// API Functions
export class OptionsAPI {
  // Option Pricing
  static async calculateOptionPrice(request: OptionPricingRequest): Promise<OptionPricingResponse> {
    const response = await api.post<OptionPricingResponse>('/pricing/black-scholes', request);
    return response.data;
  }

  // Greeks Calculation
  static async calculateGreeks(request: GreeksRequest): Promise<GreeksResponse> {
    const response = await api.post<GreeksResponse>('/greeks', request);
    return response.data;
  }

  // Implied Volatility
  static async calculateImpliedVolatility(request: ImpliedVolatilityRequest): Promise<ImpliedVolatilityResponse> {
    const response = await api.post<ImpliedVolatilityResponse>('/implied-volatility', request);
    return response.data;
  }

  // Option Chain Analysis
  static async analyzeOptionChain(request: OptionChainRequest): Promise<OptionChainResponse> {
    const response = await api.post<OptionChainResponse>('/option-chain', request);
    return response.data;
  }

  // Batch Pricing
  static async batchPricing(request: BatchPricingRequest): Promise<BatchPricingResponse> {
    const response = await api.post<BatchPricingResponse>('/pricing/batch', request);
    return response.data;
  }

  // Portfolio Risk Analysis
  static async calculateRiskMetrics(request: RiskMetricsRequest): Promise<RiskMetricsResponse> {
    const response = await api.post<RiskMetricsResponse>('/risk-metrics', request);
    return response.data;
  }

  // Health Check
  static async healthCheck(): Promise<{ status: string }> {
    const response = await api.get('/health');
    return response.data;
  }

  // Model Information
  static async getModelInfo(): Promise<any> {
    const response = await api.get('/models/info');
    return response.data;
  }
}

// Utility functions
export const formatCurrency = (value: number): string => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
    maximumFractionDigits: 3,
  }).format(value);
};

export const formatPercentage = (value: number, decimals: number = 1): string => {
  return `${(value * 100).toFixed(decimals)}%`;
};

export const formatGreek = (value: number, decimals: number = 4): string => {
  return value.toFixed(decimals);
};

export const getMoneyness = (S: number, K: number, threshold: number = 0.02): string => {
  const ratio = S / K;
  if (ratio > 1 + threshold) return 'ITM';
  if (ratio < 1 - threshold) return 'OTM';
  return 'ATM';
};

export const getProfitLossClass = (value: number): string => {
  if (value > 0) return 'profit';
  if (value < 0) return 'loss';
  return 'neutral';
};

export default api;

// Re-export all types to ensure they're available at runtime
export type { 
  OptionPricingRequest, 
  OptionPricingResponse,
  GreeksRequest,
  GreeksResponse,
  ImpliedVolatilityRequest,
  ImpliedVolatilityResponse,
  OptionChainRequest,
  OptionChainResponse,
  OptionChainItem,
  BatchPricingRequest,
  BatchPricingResponse,
  RiskMetricsRequest,
  RiskMetricsResponse
};