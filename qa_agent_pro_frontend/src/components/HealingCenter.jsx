import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';

const HealingCenter = () => {
  const [activeHealingActions, setActiveHealingActions] = useState([]);
  const [healingHistory, setHealingHistory] = useState([]);
  const [selectedAction, setSelectedAction] = useState(null);

  useEffect(() => {
    // Simulate loading healing data
    setActiveHealingActions([
      {
        id: 'heal_001',
        testName: 'E-commerce Checkout Payment',
        issue: 'Element locator stale - payment submit button',
        strategy: 'Robust Locator Generation',
        status: 'in_progress',
        confidence: 0.92,
        estimatedCompletion: '2 minutes',
        startTime: new Date(Date.now() - 45000),
        locatorCandidates: [
          { strategy: 'ID', selector: '#payment-submit-btn', priority: 1, confidence: 0.9 },
          { strategy: 'Data-testid', selector: '[data-testid="submit-button"]', priority: 2, confidence: 0.85 },
          { strategy: 'ARIA Label', selector: '[aria-label*="submit"]', priority: 3, confidence: 0.8 },
          { strategy: 'Text Content', selector: 'button:contains("Submit")', priority: 4, confidence: 0.75 },
          { strategy: 'CSS Selector', selector: 'form button[type="submit"]', priority: 5, confidence: 0.7 },
          { strategy: 'XPath', selector: '//button[@type="submit"]', priority: 6, confidence: 0.65 }
        ]
      },
      {
        id: 'heal_002',
        testName: 'Product Search Performance',
        issue: 'Timeout failure - search API response delay',
        strategy: 'Adaptive Timeout Optimization',
        status: 'analyzing',
        confidence: 0.88,
        estimatedCompletion: '5 minutes',
        startTime: new Date(Date.now() - 120000),
        optimizations: [
          { type: 'Base Timeout', current: '30s', recommended: '45s', reason: 'Historical performance analysis' },
          { type: 'Retry Count', current: '3', recommended: '5', reason: 'Network variability pattern' },
          { type: 'Backoff Strategy', current: 'linear', recommended: 'exponential', reason: 'Better congestion handling' }
        ]
      },
      {
        id: 'heal_003',
        testName: 'User Registration API',
        issue: 'Network connectivity intermittent failures',
        strategy: 'Intelligent Retry Mechanism',
        status: 'completed',
        confidence: 0.95,
        completedTime: new Date(Date.now() - 300000),
        improvements: [
          'Added jitter to prevent thundering herd',
          'Implemented circuit breaker pattern',
          'Enhanced network connectivity checks',
          'Adaptive delay based on failure patterns'
        ]
      }
    ]);

    setHealingHistory([
      { date: '2025-08-31', successful: 15, failed: 2, efficiency: 88 },
      { date: '2025-08-30', successful: 12, failed: 1, efficiency: 92 },
      { date: '2025-08-29', successful: 18, failed: 3, efficiency: 86 },
      { date: '2025-08-28', successful: 14, failed: 2, efficiency: 88 },
      { date: '2025-08-27', successful: 16, failed: 1, efficiency: 94 },
      { date: '2025-08-26', successful: 13, failed: 2, efficiency: 87 },
      { date: '2025-08-25', successful: 19, failed: 1, efficiency: 95 }
    ]);
  }, []);

  const getStatusColor = (status) => {
    switch (status) {
      case 'completed': return 'text-green-400 bg-green-900/20 border-green-400';
      case 'in_progress': return 'text-blue-400 bg-blue-900/20 border-blue-400';
      case 'analyzing': return 'text-yellow-400 bg-yellow-900/20 border-yellow-400';
      case 'failed': return 'text-red-400 bg-red-900/20 border-red-400';
      default: return 'text-slate-400 bg-slate-900/20 border-slate-400';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed': return '✅';
      case 'in_progress': return '🔄';
      case 'analyzing': return '🔍';
      case 'failed': return '❌';
      default: return '⏸️';
    }
  };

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

  const HealingActionCard = ({ action }) => (
    <motion.div
      className={`card p-6 cursor-pointer border-l-4 ${
        action.status === 'completed' ? 'border-green-400' :
        action.status === 'in_progress' ? 'border-blue-400' :
        action.status === 'analyzing' ? 'border-yellow-400' : 'border-slate-400'
      }`}
      whileHover={{ scale: 1.02, y: -2 }}
      whileTap={{ scale: 0.98 }}
      onClick={() => setSelectedAction(action)}
      layout
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="text-2xl">{getStatusIcon(action.status)}</div>
          <div>
            <h3 className="font-bold text-white text-lg">{action.testName}</h3>
            <p className="text-sm text-slate-400">{action.strategy}</p>
          </div>
        </div>
        <div className="text-right">
          <div className={`status-badge ${getStatusColor(action.status)} border`}>
            {action.status.replace('_', ' ').toUpperCase()}
          </div>
          <div className="text-xs text-slate-400 mt-1">
            Confidence: {Math.round(action.confidence * 100)}%
          </div>
        </div>
      </div>

      <div className="bg-slate-800/30 rounded-lg p-3 mb-4">
        <p className="text-sm text-slate-300">
          <span className="text-red-400">Issue:</span> {action.issue}
        </p>
      </div>

      <div className="flex items-center justify-between text-sm">
        <div className="text-slate-400">
          {action.status === 'completed' 
            ? `Completed ${formatTimeAgo(action.completedTime)}`
            : action.status === 'in_progress'
            ? `Started ${formatTimeAgo(action.startTime)} • ETA: ${action.estimatedCompletion}`
            : `Analyzing since ${formatTimeAgo(action.startTime)}`
          }
        </div>
        <div className="text-blue-400 hover:text-blue-300 cursor-pointer">
          View Details →
        </div>
      </div>

      {/* Progress indicator for active healing */}
      {action.status === 'in_progress' && (
        <div className="mt-4">
          <div className="flex justify-between text-xs text-slate-400 mb-1">
            <span>Healing Progress</span>
            <span>75%</span>
          </div>
          <div className="w-full bg-slate-700 rounded-full h-2">
            <motion.div
              className="bg-blue-400 h-2 rounded-full"
              initial={{ width: 0 }}
              animate={{ width: '75%' }}
              transition={{ duration: 2, ease: 'easeInOut' }}
            />
          </div>
        </div>
      )}
    </motion.div>
  );

  const HealingDetailModal = ({ action, onClose }) => (
    <motion.div
      className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div
        className="card max-w-4xl w-full max-h-[90vh] overflow-auto p-6"
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.9, opacity: 0 }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center space-x-3">
            <div className="text-3xl">{getStatusIcon(action.status)}</div>
            <div>
              <h2 className="text-2xl font-bold text-white">{action.testName}</h2>
              <p className="text-slate-400">{action.strategy}</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white transition-colors"
          >
            ✕
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Issue Details */}
          <div className="space-y-4">
            <div>
              <h3 className="text-lg font-semibold text-white mb-2">🔍 Issue Analysis</h3>
              <div className="bg-red-900/20 border border-red-400/30 rounded-lg p-4">
                <p className="text-red-300">{action.issue}</p>
              </div>
            </div>

            {/* Locator Candidates */}
            {action.locatorCandidates && (
              <div>
                <h3 className="text-lg font-semibold text-white mb-2">🎯 Locator Strategies</h3>
                <div className="space-y-2">
                  {action.locatorCandidates.map((candidate, index) => (
                    <div
                      key={index}
                      className="bg-slate-800/30 rounded-lg p-3 border border-slate-600/30"
                    >
                      <div className="flex items-center justify-between mb-2">
                        <span className="font-medium text-white">
                          Priority {candidate.priority}: {candidate.strategy}
                        </span>
                        <span className="text-sm text-blue-400">
                          {Math.round(candidate.confidence * 100)}%
                        </span>
                      </div>
                      <code className="text-sm text-green-400 bg-slate-900/50 px-2 py-1 rounded">
                        {candidate.selector}
                      </code>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Optimizations */}
            {action.optimizations && (
              <div>
                <h3 className="text-lg font-semibold text-white mb-2">⚡ Optimizations</h3>
                <div className="space-y-2">
                  {action.optimizations.map((opt, index) => (
                    <div
                      key={index}
                      className="bg-slate-800/30 rounded-lg p-3 border border-slate-600/30"
                    >
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-medium text-white">{opt.type}</span>
                      </div>
                      <div className="text-sm text-slate-300">
                        <span className="text-red-400">{opt.current}</span>
                        <span className="mx-2">→</span>
                        <span className="text-green-400">{opt.recommended}</span>
                      </div>
                      <p className="text-xs text-slate-400 mt-1">{opt.reason}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Improvements */}
            {action.improvements && (
              <div>
                <h3 className="text-lg font-semibold text-white mb-2">✅ Improvements Applied</h3>
                <div className="space-y-2">
                  {action.improvements.map((improvement, index) => (
                    <div
                      key={index}
                      className="flex items-center space-x-2 text-sm text-green-300"
                    >
                      <span>✓</span>
                      <span>{improvement}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Healing Timeline */}
          <div>
            <h3 className="text-lg font-semibold text-white mb-2">⏱️ Healing Timeline</h3>
            <div className="space-y-3">
              <div className="flex items-center space-x-3">
                <div className="w-3 h-3 bg-blue-400 rounded-full"></div>
                <div>
                  <p className="text-sm text-white">Healing initiated</p>
                  <p className="text-xs text-slate-400">{formatTimeAgo(action.startTime)}</p>
                </div>
              </div>
              
              {action.status !== 'analyzing' && (
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-yellow-400 rounded-full"></div>
                  <div>
                    <p className="text-sm text-white">Root cause analysis completed</p>
                    <p className="text-xs text-slate-400">
                      Confidence: {Math.round(action.confidence * 100)}%
                    </p>
                  </div>
                </div>
              )}

              {action.status === 'in_progress' && (
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-blue-400 rounded-full animate-pulse"></div>
                  <div>
                    <p className="text-sm text-white">Applying healing strategies</p>
                    <p className="text-xs text-slate-400">ETA: {action.estimatedCompletion}</p>
                  </div>
                </div>
              )}

              {action.status === 'completed' && (
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-green-400 rounded-full"></div>
                  <div>
                    <p className="text-sm text-white">Healing completed successfully</p>
                    <p className="text-xs text-slate-400">{formatTimeAgo(action.completedTime)}</p>
                  </div>
                </div>
              )}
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
          <h1 className="text-3xl font-bold text-white">🔧 Healing Center</h1>
          <p className="text-slate-400 mt-1">
            Autonomous test healing and optimization center
          </p>
        </div>
        <div className="flex items-center space-x-4">
          <motion.button
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium transition-colors"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            🔍 Scan for Issues
          </motion.button>
          <motion.button
            className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg font-medium transition-colors"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            🔧 Auto-Heal All
          </motion.button>
        </div>
      </div>

      {/* Healing Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {[
          { label: 'Active Healing', value: activeHealingActions.filter(a => a.status === 'in_progress').length, color: 'text-blue-400', icon: '🔄' },
          { label: 'Completed Today', value: activeHealingActions.filter(a => a.status === 'completed').length, color: 'text-green-400', icon: '✅' },
          { label: 'Success Rate', value: '94%', color: 'text-purple-400', icon: '📈' },
          { label: 'Time Saved', value: '12.5h', color: 'text-orange-400', icon: '⏱️' }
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

      {/* Active Healing Actions */}
      <div>
        <h2 className="text-xl font-bold text-white mb-4">🔄 Active Healing Actions</h2>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {activeHealingActions.map((action) => (
            <HealingActionCard key={action.id} action={action} />
          ))}
        </div>
      </div>

      {/* Healing History Chart */}
      <motion.div
        className="card p-6"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.3 }}
      >
        <h3 className="text-lg font-bold text-white mb-4">📊 Healing History (Last 7 Days)</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={healingHistory}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.1)" />
            <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
            <YAxis stroke="#94a3b8" fontSize={12} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(15, 23, 42, 0.9)',
                border: '1px solid rgba(148, 163, 184, 0.3)',
                borderRadius: '8px',
                color: 'white'
              }}
            />
            <Bar dataKey="successful" fill="#22c55e" name="Successful" radius={[2, 2, 0, 0]} />
            <Bar dataKey="failed" fill="#ef4444" name="Failed" radius={[2, 2, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </motion.div>

      {/* Healing Detail Modal */}
      <AnimatePresence>
        {selectedAction && (
          <HealingDetailModal
            action={selectedAction}
            onClose={() => setSelectedAction(null)}
          />
        )}
      </AnimatePresence>
    </div>
  );
};

export default HealingCenter;
