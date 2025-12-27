import React, { useState } from 'react';
import { Calculator, Activity, Search, Table, BarChart3, Menu, X } from 'lucide-react';
import OptionPricingCalculator from './components/OptionPricingCalculator';
import GreeksVisualization from './components/GreeksVisualization';
import ImpliedVolatilityCalculator from './components/ImpliedVolatilityCalculator';
import OptionChainTable from './components/OptionChainTable';

type TabKey = 'pricing' | 'greeks' | 'iv' | 'chain' | 'portfolio';

interface Tab {
  key: TabKey;
  label: string;
  icon: React.ReactNode;
  description: string;
}

const tabs: Tab[] = [
  {
    key: 'pricing',
    label: 'Option Pricing',
    icon: <Calculator className="w-5 h-5" />,
    description: 'Black-Scholes pricing with live Greeks'
  },
  {
    key: 'greeks',
    label: 'Greeks Analysis',
    icon: <Activity className="w-5 h-5" />,
    description: 'Interactive Greeks visualization'
  },
  {
    key: 'iv',
    label: 'Implied Volatility',
    icon: <Search className="w-5 h-5" />,
    description: 'Extract market volatility expectations'
  },
  {
    key: 'chain',
    label: 'Option Chain',
    icon: <Table className="w-5 h-5" />,
    description: 'Complete strike analysis'
  }
];

function App() {
  const [activeTab, setActiveTab] = useState<TabKey>('pricing');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const renderTabContent = () => {
    switch (activeTab) {
      case 'pricing':
        return <OptionPricingCalculator />;
      case 'greeks':
        return <GreeksVisualization />;
      case 'iv':
        return <ImpliedVolatilityCalculator />;
      case 'chain':
        return <OptionChainTable />;
      default:
        return <OptionPricingCalculator />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <BarChart3 className="w-8 h-8 text-blue-600" />
              <div>
                <h1 className="text-xl font-bold text-gray-900">Options Analytics Dashboard</h1>
                <p className="text-sm text-gray-600 hidden sm:block">
                  Implied Volatility & Greeks Analysis
                </p>
              </div>
            </div>

            {/* Mobile menu button */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 rounded-lg hover:bg-gray-100"
            >
              {mobileMenuOpen ? <X className="w-6 h-6" /> : <Menu className="w-6 h-6" />}
            </button>

            {/* Desktop navigation */}
            <nav className="hidden md:flex space-x-1">
              {tabs.map((tab) => {
                const isActive = activeTab === tab.key;
                return (
                  <button
                    key={tab.key}
                    onClick={() => setActiveTab(tab.key)}
                    className={`px-4 py-2 rounded-lg flex items-center gap-2 text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-blue-100 text-blue-700'
                        : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                    }`}
                  >
                    {tab.icon}
                    <span className="hidden lg:block">{tab.label}</span>
                  </button>
                );
              })}
            </nav>
          </div>

          {/* Mobile navigation */}
          {mobileMenuOpen && (
            <div className="md:hidden border-t border-gray-200 py-4">
              <div className="grid grid-cols-1 gap-2">
                {tabs.map((tab) => {
                  const isActive = activeTab === tab.key;
                  return (
                    <button
                      key={tab.key}
                      onClick={() => {
                        setActiveTab(tab.key);
                        setMobileMenuOpen(false);
                      }}
                      className={`p-3 rounded-lg flex items-center gap-3 text-left transition-colors ${
                        isActive
                          ? 'bg-blue-100 text-blue-700'
                          : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                      }`}
                    >
                      {tab.icon}
                      <div>
                        <div className="font-medium">{tab.label}</div>
                        <div className="text-xs text-gray-500">{tab.description}</div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Tab description */}
        <div className="mb-6">
          <div className="flex items-center gap-3 mb-2">
            {tabs.find(tab => tab.key === activeTab)?.icon}
            <h2 className="text-2xl font-bold text-gray-900">
              {tabs.find(tab => tab.key === activeTab)?.label}
            </h2>
          </div>
          <p className="text-gray-600">
            {tabs.find(tab => tab.key === activeTab)?.description}
          </p>
        </div>

        {/* Tab Content */}
        <div className="mb-8">
          {renderTabContent()}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 py-8 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center text-gray-600">
            <p className="text-sm">
              Options Analytics Dashboard - Built with React, TypeScript, and FastAPI
            </p>
            <p className="text-xs mt-2">
              Powered by Black-Scholes mathematical models with real-time calculations
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
