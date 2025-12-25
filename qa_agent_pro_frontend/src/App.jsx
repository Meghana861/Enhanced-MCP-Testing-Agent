import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import MainDashboard from './components/MainDashboard';
import TestDetailsPanel from './components/TestDetailsPanel';
import HealingCenter from './components/HealingCenter';
import AnalyticsView from './components/AnalyticsView';
import DynamicGenerator from './components/DynamicGenerator';
import LiveExecution from './components/LiveExecution';
import Reports from './components/Reports';
import TestCases from './components/TestCases';
import './App.css';

// Mock WebSocket service for real-time updates
class MockWebSocketService {
  constructor() {
    this.listeners = [];
    this.isConnected = false;
  }

  connect() {
    this.isConnected = true;
    // Simulate real-time data updates
    this.interval = setInterval(() => {
      this.emit('agentUpdate', this.generateMockUpdate());
    }, 3000);
  }

  disconnect() {
    this.isConnected = false;
    if (this.interval) {
      clearInterval(this.interval);
    }
  }

  on(event, callback) {
    this.listeners.push({ event, callback });
  }

  emit(event, data) {
    this.listeners
      .filter(listener => listener.event === event)
      .forEach(listener => listener.callback(data));
  }

  generateMockUpdate() {
    const updates = [
      {
        type: 'healing_action',
        message: '🔧 Self-healing: Payment button locator updated with 6 fallback strategies',
        severity: 'success',
        timestamp: new Date().toISOString(),
        details: {
          testId: 'payment_flow_001',
          healingStrategy: 'robust_locator_generation',
          confidence: 0.92
        }
      },
      {
        type: 'discovery',
        message: '🔍 AI Discovery: New API endpoint detected - /api/v2/user/preferences',
        severity: 'info',
        timestamp: new Date().toISOString(),
        details: {
          endpoint: '/api/v2/user/preferences',
          testCasesGenerated: 3
        }
      },
      {
        type: 'critical_failure',
        message: '⚠️ Critical path failure detected on checkout flow. Initiating healing sequence',
        severity: 'warning',
        timestamp: new Date().toISOString(),
        details: {
          criticalPath: 'checkout_flow',
          failureRate: 0.85,
          estimatedFixTime: '2 minutes'
        }
      },
      {
        type: 'performance_optimization',
        message: '⚡ Performance optimization: Adaptive timeout improved search response by 40%',
        severity: 'success',
        timestamp: new Date().toISOString(),
        details: {
          improvement: '40% faster',
          testType: 'search_performance'
        }
      },
      {
        type: 'ai_insight',
        message: '💡 AI Insight: Pattern detected - Login failures spike during peak hours',
        severity: 'info',
        timestamp: new Date().toISOString(),
        details: {
          pattern: 'peak_hour_failures',
          recommendation: 'increase_timeout_during_peak'
        }
      }
    ];

    return updates[Math.floor(Math.random() * updates.length)];
  }
}

const wsService = new MockWebSocketService();

function App() {
  const [currentView, setCurrentView] = useState('generator');
  const [agentData, setAgentData] = useState({
    healthScore: 87,
    totalTests: 1247,
    passRate: 0.87,
    activeHealing: 3,
    discoveries: 12,
    insights: []
  });

  const [realtimeUpdates, setRealtimeUpdates] = useState([]);

  useEffect(() => {
    // Connect to mock WebSocket service
    wsService.connect();
    
    wsService.on('agentUpdate', (update) => {
      setRealtimeUpdates(prev => [update, ...prev.slice(0, 9)]); // Keep last 10 updates
      
      // Update agent data based on update type
      if (update.type === 'healing_action') {
        setAgentData(prev => ({
          ...prev,
          activeHealing: prev.activeHealing + 1,
          healthScore: Math.min(100, prev.healthScore + 1)
        }));
      } else if (update.type === 'discovery') {
        setAgentData(prev => ({
          ...prev,
          discoveries: prev.discoveries + 1,
          totalTests: prev.totalTests + update.details.testCasesGenerated
        }));
      }
    });

    // Simulate initial data load
    setTimeout(() => {
      setAgentData(prev => ({
        ...prev,
        insights: [
          {
            id: 1,
            type: 'performance',
            title: 'Search Performance Degraded',
            description: 'API response times increased by 45% in the last hour',
            recommendation: 'Adaptive timeout strategy has been automatically applied',
            severity: 'warning',
            autoFixed: true
          },
          {
            id: 2,
            type: 'discovery',
            title: 'New User Flow Detected',
            description: 'AI discovered a new checkout variant with social login',
            recommendation: 'Generated 5 new test cases for comprehensive coverage',
            severity: 'info',
            autoFixed: false
          },
          {
            id: 3,
            type: 'healing',
            title: 'Critical Element Healed',
            description: 'Payment submit button locator updated with 6 robust fallbacks',
            recommendation: 'Test reliability improved by 95%',
            severity: 'success',
            autoFixed: true
          }
        ]
      }));
    }, 1000);

    return () => {
      wsService.disconnect();
    };
  }, []);

  const navigation = [
    { id: 'dashboard', label: 'Dashboard', icon: '🏠' },
    { id: 'generator', label: 'Dynamic Generator', icon: '🚀' },
    { id: 'execution', label: 'Live Execution', icon: '⚡' },
    { id: 'testcases', label: 'Test Cases', icon: '📝' },
    { id: 'reports', label: 'Reports', icon: '📋' },
    { id: 'healing', label: 'Healing Center', icon: '🔧' },
    { id: 'analytics', label: 'Analytics', icon: '📊' },
    { id: 'tests', label: 'Test Details', icon: '🧪' }
  ];

  const renderCurrentView = () => {
    switch (currentView) {
      case 'dashboard':
        return <MainDashboard agentData={agentData} realtimeUpdates={realtimeUpdates} />;
      case 'generator':
        return <DynamicGenerator />;
      case 'execution':
        return <LiveExecution />;
      case 'testcases':
        return <TestCases />;
      case 'reports':
        return <Reports />;
      case 'healing':
        return <HealingCenter />;
      case 'analytics':
        return <AnalyticsView />;
      case 'tests':
        return <TestDetailsPanel />;
      default:
        return <MainDashboard agentData={agentData} realtimeUpdates={realtimeUpdates} />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 p-4 shadow-sm">
        <div className="container mx-auto flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              🤖
            </div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                QA Agent Pro
              </h1>
              <p className="text-sm text-gray-600">
                Revolutionary Self-Healing Testing System
              </p>
            </div>
          </div>
          
          {/* Real-time Status Indicator */}
          <div className="flex items-center space-x-2">
            <div className="flex items-center space-x-1">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-green-600">Live</span>
            </div>
            <div className="text-sm text-gray-600">
              Agent Health: {agentData.healthScore}%
            </div>
          </div>
        </div>
      </header>

      <div className="flex h-[calc(100vh-80px)]">
        {/* Sidebar Navigation */}
        <nav className="w-64 bg-white border-r border-gray-200 p-4 shadow-sm">
          <div className="space-y-2">
            {navigation.map((item) => (
              <motion.button
                key={item.id}
                onClick={() => setCurrentView(item.id)}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg transition-all duration-200 ${
                  currentView === item.id
                    ? 'bg-blue-50 border border-blue-200 text-blue-700'
                    : 'hover:bg-gray-50 text-gray-700 hover:text-gray-900'
                }`}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <span className="text-lg">{item.icon}</span>
                <span className="font-medium">{item.label}</span>
              </motion.button>
            ))}
          </div>

          {/* Quick Stats */}
          <div className="mt-8 space-y-4">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider">
              Quick Stats
            </h3>
            <div className="space-y-3">
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Total Tests</span>
                <span className="text-sm font-semibold text-blue-600">
                  {agentData.totalTests.toLocaleString()}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Active Healing</span>
                <span className="text-sm font-semibold text-orange-600">
                  {agentData.activeHealing}
                </span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-gray-600">Discoveries</span>
                <span className="text-sm font-semibold text-purple-600">
                  {agentData.discoveries}
                </span>
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="flex-1 bg-gray-50 overflow-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={currentView}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              {renderCurrentView()}
            </motion.div>
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}

export default App;
