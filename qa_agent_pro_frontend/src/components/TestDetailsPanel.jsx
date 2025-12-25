import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const TestDetailsPanel = () => {
  const [tests, setTests] = useState([]);
  const [selectedTest, setSelectedTest] = useState(null);
  const [filterStatus, setFilterStatus] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    // Simulate loading test data
    setTests([
      {
        id: 'test_001',
        name: 'E-commerce Checkout Payment Flow',
        status: 'healed',
        type: 'functional',
        lastRun: new Date(Date.now() - 300000),
        executionTime: '2.4s',
        passRate: 0.98,
        healingHistory: [
          {
            date: new Date(Date.now() - 86400000),
            issue: 'Payment button locator stale',
            solution: 'Robust locator generation with 6 fallbacks',
            success: true
          }
        ],
        steps: [
          { id: 1, action: 'Navigate to product page', status: 'passed', duration: '0.8s' },
          { id: 2, action: 'Add product to cart', status: 'passed', duration: '0.3s' },
          { id: 3, action: 'Proceed to checkout', status: 'passed', duration: '0.5s' },
          { id: 4, action: 'Fill payment information', status: 'passed', duration: '0.4s' },
          { id: 5, action: 'Submit payment (HEALED)', status: 'healed', duration: '0.4s' }
        ],
        insights: [
          'Test reliability improved by 95% after healing',
          'Payment flow shows consistent performance',
          'No further healing required'
        ]
      },
      {
        id: 'test_002',
        name: 'Product Search Performance',
        status: 'optimized',
        type: 'performance',
        lastRun: new Date(Date.now() - 120000),
        executionTime: '1.8s',
        passRate: 0.92,
        healingHistory: [
          {
            date: new Date(Date.now() - 1800000),
            issue: 'Search timeout failures',
            solution: 'Adaptive timeout optimization',
            success: true
          }
        ],
        steps: [
          { id: 1, action: 'Navigate to search page', status: 'passed', duration: '0.5s' },
          { id: 2, action: 'Enter search query', status: 'passed', duration: '0.2s' },
          { id: 3, action: 'Wait for results (OPTIMIZED)', status: 'optimized', duration: '1.1s' }
        ],
        insights: [
          'Response time improved by 40% with adaptive timeouts',
          'Search performance now stable across all conditions',
          'Monitoring performance patterns for further optimization'
        ]
      },
      {
        id: 'test_003',
        name: 'User Registration API',
        status: 'passed',
        type: 'api',
        lastRun: new Date(Date.now() - 60000),
        executionTime: '0.9s',
        passRate: 0.95,
        healingHistory: [],
        steps: [
          { id: 1, action: 'Prepare user data', status: 'passed', duration: '0.1s' },
          { id: 2, action: 'Send registration request', status: 'passed', duration: '0.6s' },
          { id: 3, action: 'Verify response', status: 'passed', duration: '0.2s' }
        ],
        insights: [
          'Consistent API performance',
          'No healing required',
          'Excellent reliability score'
        ]
      },
      {
        id: 'test_004',
        name: 'Login Flow Validation',
        status: 'failed',
        type: 'functional',
        lastRun: new Date(Date.now() - 900000),
        executionTime: '3.2s',
        passRate: 0.73,
        healingHistory: [],
        steps: [
          { id: 1, action: 'Navigate to login page', status: 'passed', duration: '0.8s' },
          { id: 2, action: 'Enter credentials', status: 'passed', duration: '0.4s' },
          { id: 3, action: 'Click submit button', status: 'failed', duration: '2.0s' }
        ],
        insights: [
          'Potential healing candidate detected',
          'Submit button locator may need update',
          'Scheduled for healing analysis'
        ],
        needsHealing: true
      },
      {
        id: 'test_005',
        name: 'Visual Regression - Header Component',
        status: 'passed',
        type: 'visual',
        lastRun: new Date(Date.now() - 180000),
        executionTime: '4.1s',
        passRate: 0.89,
        healingHistory: [],
        steps: [
          { id: 1, action: 'Load page', status: 'passed', duration: '1.2s' },
          { id: 2, action: 'Wait for header render', status: 'passed', duration: '0.5s' },
          { id: 3, action: 'Capture screenshot', status: 'passed', duration: '1.4s' },
          { id: 4, action: 'Compare with baseline', status: 'passed', duration: '1.0s' }
        ],
        insights: [
          'Visual consistency maintained',
          'No layout regressions detected',
          'Baseline images up to date'
        ]
      }
    ]);
  }, []);

  const getStatusColor = (status) => {
    switch (status) {
      case 'passed': return 'text-green-400 bg-green-900/20 border-green-400';
      case 'failed': return 'text-red-400 bg-red-900/20 border-red-400';
      case 'healed': return 'text-blue-400 bg-blue-900/20 border-blue-400';
      case 'optimized': return 'text-purple-400 bg-purple-900/20 border-purple-400';
      default: return 'text-slate-400 bg-slate-900/20 border-slate-400';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'passed': return '✅';
      case 'failed': return '❌';
      case 'healed': return '🔧';
      case 'optimized': return '⚡';
      default: return '⏸️';
    }
  };

  const getTypeIcon = (type) => {
    switch (type) {
      case 'functional': return '🔧';
      case 'api': return '🌐';
      case 'performance': return '⚡';
      case 'visual': return '👁️';
      case 'security': return '🔒';
      default: return '🧪';
    }
  };

  const filteredTests = tests.filter(test => {
    const matchesStatus = filterStatus === 'all' || test.status === filterStatus;
    const matchesSearch = test.name.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesStatus && matchesSearch;
  });

  const formatTimeAgo = (date) => {
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    return date.toLocaleDateString();
  };

  const TestCard = ({ test }) => (
    <motion.div
      className={`card p-6 cursor-pointer border-l-4 ${
        test.status === 'passed' ? 'border-green-400' :
        test.status === 'failed' ? 'border-red-400' :
        test.status === 'healed' ? 'border-blue-400' :
        test.status === 'optimized' ? 'border-purple-400' : 'border-slate-400'
      } ${test.needsHealing ? 'ring-2 ring-yellow-400/30' : ''}`}
      whileHover={{ scale: 1.02, y: -2 }}
      whileTap={{ scale: 0.98 }}
      onClick={() => setSelectedTest(test)}
      layout
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="text-2xl">{getTypeIcon(test.type)}</div>
          <div>
            <h3 className="font-bold text-white text-lg">{test.name}</h3>
            <div className="flex items-center space-x-2 mt-1">
              <span className="text-sm text-slate-400 capitalize">{test.type}</span>
              <span className="text-slate-600">•</span>
              <span className="text-sm text-slate-400">Pass Rate: {Math.round(test.passRate * 100)}%</span>
            </div>
          </div>
        </div>
        
        <div className="flex flex-col items-end space-y-2">
          <div className={`status-badge ${getStatusColor(test.status)} border`}>
            {getStatusIcon(test.status)} {test.status.toUpperCase()}
          </div>
          {test.needsHealing && (
            <div className="status-badge bg-yellow-900/20 text-yellow-400 border border-yellow-400">
              🔍 Needs Healing
            </div>
          )}
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div>
          <span className="text-sm text-slate-400">Last Run</span>
          <p className="text-white font-medium">{formatTimeAgo(test.lastRun)}</p>
        </div>
        <div>
          <span className="text-sm text-slate-400">Execution Time</span>
          <p className="text-white font-medium">{test.executionTime}</p>
        </div>
      </div>

      {test.healingHistory.length > 0 && (
        <div className="bg-blue-900/20 border border-blue-400/30 rounded-lg p-3 mb-4">
          <div className="flex items-center space-x-2 mb-2">
            <span className="text-blue-400">🔧</span>
            <span className="text-sm font-medium text-blue-300">Recently Healed</span>
          </div>
          <p className="text-sm text-slate-300">{test.healingHistory[0].solution}</p>
        </div>
      )}

      <div className="flex items-center justify-between text-sm">
        <div className="text-slate-400">
          {test.steps.length} test steps
        </div>
        <div className="text-blue-400 hover:text-blue-300">
          View Details →
        </div>
      </div>
    </motion.div>
  );

  const TestDetailModal = ({ test, onClose }) => (
    <motion.div
      className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div
        className="card max-w-6xl w-full max-h-[90vh] overflow-auto p-6"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="text-3xl">{getTypeIcon(test.type)}</div>
            <div>
              <h2 className="text-2xl font-bold text-white">{test.name}</h2>
              <div className="flex items-center space-x-4 mt-1">
                <span className={`status-badge ${getStatusColor(test.status)} border`}>
                  {getStatusIcon(test.status)} {test.status.toUpperCase()}
                </span>
                <span className="text-slate-400 capitalize">{test.type} Test</span>
              </div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white transition-colors"
          >
            ✕
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Test Execution Details */}
          <div className="lg:col-span-2 space-y-6">
            {/* Test Steps */}
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">🧪 Test Steps</h3>
              <div className="space-y-3">
                {test.steps.map((step, index) => (
                  <div
                    key={step.id}
                    className={`bg-slate-800/30 rounded-lg p-4 border-l-4 ${
                      step.status === 'passed' ? 'border-green-400' :
                      step.status === 'failed' ? 'border-red-400' :
                      step.status === 'healed' ? 'border-blue-400' :
                      step.status === 'optimized' ? 'border-purple-400' : 'border-slate-400'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center space-x-3">
                        <span className="text-slate-400 font-mono text-sm">#{step.id}</span>
                        <span className="text-white font-medium">{step.action}</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span className={`status-badge ${getStatusColor(step.status)} border text-xs`}>
                          {getStatusIcon(step.status)} {step.status}
                        </span>
                        <span className="text-xs text-slate-400">{step.duration}</span>
                      </div>
                    </div>
                    
                    {(step.status === 'healed' || step.status === 'optimized') && (
                      <div className="mt-2 text-sm text-blue-300">
                        💡 {step.status === 'healed' ? 'Element locator updated with robust fallback strategies' : 'Timeout optimized with adaptive strategy'}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Healing History */}
            {test.healingHistory.length > 0 && (
              <div>
                <h3 className="text-lg font-semibold text-white mb-4">🔧 Healing History</h3>
                <div className="space-y-3">
                  {test.healingHistory.map((healing, index) => (
                    <div
                      key={index}
                      className="bg-blue-900/20 border border-blue-400/30 rounded-lg p-4"
                    >
                      <div className="flex items-start justify-between mb-2">
                        <div>
                          <p className="text-white font-medium">Issue Resolved</p>
                          <p className="text-sm text-red-300">{healing.issue}</p>
                        </div>
                        <span className="text-xs text-slate-400">
                          {formatTimeAgo(healing.date)}
                        </span>
                      </div>
                      <div className="mt-3">
                        <p className="text-sm text-blue-300">
                          <span className="font-medium">Solution:</span> {healing.solution}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Test Metadata and Insights */}
          <div className="space-y-6">
            {/* Test Metrics */}
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">📊 Test Metrics</h3>
              <div className="space-y-3">
                <div className="bg-slate-800/30 rounded-lg p-3">
                  <div className="text-sm text-slate-400">Pass Rate</div>
                  <div className="text-xl font-bold text-green-400">
                    {Math.round(test.passRate * 100)}%
                  </div>
                </div>
                <div className="bg-slate-800/30 rounded-lg p-3">
                  <div className="text-sm text-slate-400">Execution Time</div>
                  <div className="text-xl font-bold text-blue-400">{test.executionTime}</div>
                </div>
                <div className="bg-slate-800/30 rounded-lg p-3">
                  <div className="text-sm text-slate-400">Last Run</div>
                  <div className="text-sm text-white">{formatTimeAgo(test.lastRun)}</div>
                </div>
              </div>
            </div>

            {/* AI Insights */}
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">🧠 AI Insights</h3>
              <div className="space-y-2">
                {test.insights.map((insight, index) => (
                  <div
                    key={index}
                    className="bg-slate-800/30 rounded-lg p-3 text-sm text-slate-300"
                  >
                    <span className="text-blue-400">💡</span> {insight}
                  </div>
                ))}
              </div>
            </div>

            {/* Quick Actions */}
            <div>
              <h3 className="text-lg font-semibold text-white mb-4">⚡ Quick Actions</h3>
              <div className="space-y-2">
                <motion.button
                  className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded-lg font-medium transition-colors"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  🔄 Run Test Again
                </motion.button>
                
                {test.needsHealing && (
                  <motion.button
                    className="w-full bg-purple-600 hover:bg-purple-700 text-white py-2 px-4 rounded-lg font-medium transition-colors"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    🔧 Initiate Healing
                  </motion.button>
                )}
                
                <motion.button
                  className="w-full bg-slate-600 hover:bg-slate-700 text-white py-2 px-4 rounded-lg font-medium transition-colors"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  📊 View Analytics
                </motion.button>
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </motion.div>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">🧪 Test Details</h1>
          <p className="text-slate-400 mt-1">
            Comprehensive view of all test cases and their healing status
          </p>
        </div>
      </div>

      {/* Filters and Search */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-2">
            <span className="text-sm text-slate-400">Filter by status:</span>
            {['all', 'passed', 'failed', 'healed', 'optimized'].map((status) => (
              <motion.button
                key={status}
                onClick={() => setFilterStatus(status)}
                className={`px-3 py-1 rounded-lg text-sm font-medium transition-all ${
                  filterStatus === status
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                }`}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {status === 'all' ? 'All' : status.charAt(0).toUpperCase() + status.slice(1)}
              </motion.button>
            ))}
          </div>
        </div>

        <div className="flex items-center space-x-4">
          <div className="relative">
            <input
              type="text"
              placeholder="Search tests..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="bg-slate-800 border border-slate-600 rounded-lg px-4 py-2 text-white placeholder-slate-400 focus:outline-none focus:border-blue-500 w-64"
            />
            <div className="absolute right-3 top-2.5 text-slate-400">🔍</div>
          </div>
          <div className="text-sm text-slate-400">
            {filteredTests.length} of {tests.length} tests
          </div>
        </div>
      </div>

      {/* Test Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
        {[
          { label: 'Total Tests', value: tests.length, color: 'text-blue-400', icon: '🧪' },
          { label: 'Passed', value: tests.filter(t => t.status === 'passed').length, color: 'text-green-400', icon: '✅' },
          { label: 'Failed', value: tests.filter(t => t.status === 'failed').length, color: 'text-red-400', icon: '❌' },
          { label: 'Healed', value: tests.filter(t => t.status === 'healed').length, color: 'text-blue-400', icon: '🔧' },
          { label: 'Optimized', value: tests.filter(t => t.status === 'optimized').length, color: 'text-purple-400', icon: '⚡' }
        ].map((stat, index) => (
          <motion.div
            key={stat.label}
            className="metric-card text-center"
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
          >
            <div className="text-2xl mb-2">{stat.icon}</div>
            <div className={`text-2xl font-bold ${stat.color}`}>{stat.value}</div>
            <div className="text-sm text-slate-400">{stat.label}</div>
          </motion.div>
        ))}
      </div>

      {/* Test List */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <AnimatePresence>
          {filteredTests.map((test) => (
            <TestCard key={test.id} test={test} />
          ))}
        </AnimatePresence>
      </div>

      {filteredTests.length === 0 && (
        <div className="text-center py-12">
          <div className="text-4xl mb-4">🔍</div>
          <p className="text-slate-400">No tests found matching your criteria</p>
        </div>
      )}

      {/* Test Detail Modal */}
      <AnimatePresence>
        {selectedTest && (
          <TestDetailModal
            test={selectedTest}
            onClose={() => setSelectedTest(null)}
          />
        )}
      </AnimatePresence>
    </div>
  );
};

export default TestDetailsPanel;
