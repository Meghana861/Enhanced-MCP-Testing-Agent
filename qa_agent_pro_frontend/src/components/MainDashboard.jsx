import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';
import APIService from '../services/APIService';

const MainDashboard = ({ agentData: propAgentData, realtimeUpdates: propRealtimeUpdates }) => {
  const [agentData, setAgentData] = useState(propAgentData || {
    healthScore: 87,
    totalTests: 1247,
    passRate: 0.87,
    activeHealing: 3,
    discoveries: 12,
    insights: []
  });
  const [realtimeUpdates, setRealtimeUpdates] = useState(propRealtimeUpdates || []);
  const [loading, setLoading] = useState(false);
  
  // Load real data from backend
  useEffect(() => {
    loadDashboardData();
    
    // Set up polling for real-time updates
    const cleanup = APIService.startPolling((data) => {
      if (data.dashboard) {
        setAgentData(data.dashboard);
      }
      if (data.dashboard?.realtimeUpdates) {
        setRealtimeUpdates(data.dashboard.realtimeUpdates);
      }
    });
    
    return cleanup;
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const dashboardData = await APIService.getDashboardSummary();
      setAgentData(dashboardData);
      setRealtimeUpdates(dashboardData.realtimeUpdates || []);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
      // Keep using prop data or default values if backend is unavailable
    } finally {
      setLoading(false);
    }
  };

  const [healthScore, setHealthScore] = useState(agentData.healthScore);
  
  useEffect(() => {
    setHealthScore(agentData.healthScore);
  }, [agentData.healthScore]);

  // Central Health Score Component
  const HealthScoreDial = ({ score }) => {
    const circumference = 2 * Math.PI * 100;
    const strokeDasharray = circumference;
    const strokeDashoffset = circumference - (score / 100) * circumference;
    
    const getColor = (score) => {
      if (score >= 90) return 'text-green-400';
      if (score >= 70) return 'text-yellow-400';
      return 'text-red-400';
    };

    const getRingColor = (score) => {
      if (score >= 90) return '#22c55e';
      if (score >= 70) return '#eab308';
      return '#ef4444';
    };

    return (
      <div className="relative w-64 h-64 mx-auto">
        <svg className="w-full h-full transform -rotate-90" viewBox="0 0 220 220">
          {/* Background ring */}
          <circle
            cx="110"
            cy="110"
            r="100"
            stroke="rgba(148, 163, 184, 0.2)"
            strokeWidth="8"
            fill="none"
          />
          {/* Progress ring */}
          <circle
            cx="110"
            cy="110"
            r="100"
            stroke={getRingColor(score)}
            strokeWidth="8"
            fill="none"
            strokeLinecap="round"
            strokeDasharray={strokeDasharray}
            strokeDashoffset={strokeDashoffset}
            className="transition-all duration-1000 ease-out"
            style={{
              filter: `drop-shadow(0 0 10px ${getRingColor(score)}40)`,
            }}
          />
        </svg>
        
        {/* Center content */}
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <motion.div
            className={`text-4xl font-bold ${getColor(score)}`}
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.5, type: 'spring' }}
          >
            {score}%
          </motion.div>
          <div className="text-sm text-slate-400 mt-1">Agent Health Score</div>
          <div className="text-xs text-slate-500 mt-1">
            {score >= 90 ? 'Excellent' : score >= 70 ? 'Good' : 'Needs Attention'}
          </div>
        </div>
      </div>
    );
  };

  // Test Distribution Data
  const testDistributionData = [
    { name: 'Functional', value: 45, color: '#3b82f6' },
    { name: 'UI/Visual', value: 25, color: '#8b5cf6' },
    { name: 'API', value: 20, color: '#10b981' },
    { name: 'Performance', value: 10, color: '#f59e0b' }
  ];

  // Performance trend data
  const performanceData = [
    { time: '00:00', score: 78 },
    { time: '04:00', score: 82 },
    { time: '08:00', score: 75 },
    { time: '12:00', score: 87 },
    { time: '16:00', score: 90 },
    { time: '20:00', score: healthScore }
  ];

  // Healing activity data
  const healingData = [
    { category: 'Locator Fixes', count: 15, color: '#3b82f6' },
    { category: 'Timeout Optimization', count: 8, color: '#8b5cf6' },
    { category: 'Retry Logic', count: 12, color: '#10b981' },
    { category: 'Performance Tuning', count: 5, color: '#f59e0b' }
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Intelligent Dashboard</h1>
          <p className="text-slate-400 mt-1">
            Real-time insights from your autonomous testing system
          </p>
        </div>
        <div className="flex items-center space-x-4">
          <div className="text-right">
            <div className="text-2xl font-bold text-white">
              {agentData.totalTests.toLocaleString()}
            </div>
            <div className="text-sm text-slate-400">Total Tests</div>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold text-green-400">
              {Math.round(agentData.passRate * 100)}%
            </div>
            <div className="text-sm text-slate-400">Pass Rate</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Central Health Score */}
        <div className="lg:col-span-1">
          <motion.div
            className="card p-8 text-center"
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ duration: 0.5 }}
          >
            <HealthScoreDial score={healthScore} />
            
            {/* Quick Actions */}
            <div className="mt-6 grid grid-cols-2 gap-3">
              <motion.button
                className="bg-blue-600/20 hover:bg-blue-600/30 border border-blue-500/30 rounded-lg p-3 text-sm font-medium text-blue-300 transition-all duration-200"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                🔍 Discover
              </motion.button>
              <motion.button
                className="bg-purple-600/20 hover:bg-purple-600/30 border border-purple-500/30 rounded-lg p-3 text-sm font-medium text-purple-300 transition-all duration-200"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                🔧 Heal All
              </motion.button>
            </div>
          </motion.div>
        </div>

        {/* Proactive Insights Panel */}
        <div className="lg:col-span-2">
          <motion.div
            className="card p-6"
            initial={{ x: 20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-xl font-bold text-white">🧠 Proactive Insights</h2>
              <div className="flex items-center space-x-2">
                <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                <span className="text-sm text-green-400">AI Active</span>
              </div>
            </div>
            
            <div className="space-y-3 max-h-80 overflow-auto">
              {agentData.insights.map((insight) => (
                <motion.div
                  key={insight.id}
                  className={`p-4 rounded-lg border-l-4 ${
                    insight.severity === 'success'
                      ? 'bg-green-900/20 border-green-400'
                      : insight.severity === 'warning'
                      ? 'bg-yellow-900/20 border-yellow-400'
                      : 'bg-blue-900/20 border-blue-400'
                  }`}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3 }}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2">
                        <h3 className="font-semibold text-white">{insight.title}</h3>
                        {insight.autoFixed && (
                          <span className="status-success">Auto-Fixed</span>
                        )}
                      </div>
                      <p className="text-sm text-slate-300 mt-1">{insight.description}</p>
                      <p className="text-sm text-slate-400 mt-2 italic">
                        💡 {insight.recommendation}
                      </p>
                    </div>
                    <div className="ml-4">
                      {insight.type === 'healing' && '🔧'}
                      {insight.type === 'discovery' && '🔍'}
                      {insight.type === 'performance' && '⚡'}
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>

      {/* Test Status and Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
        {/* Test Distribution */}
        <motion.div
          className="card p-6"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">📊 Test Distribution</h3>
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={testDistributionData}
                cx="50%"
                cy="50%"
                innerRadius={40}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
              >
                {testDistributionData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: 'rgba(15, 23, 42, 0.9)',
                  border: '1px solid rgba(148, 163, 184, 0.3)',
                  borderRadius: '8px',
                  color: 'white'
                }}
              />
            </PieChart>
          </ResponsiveContainer>
          <div className="grid grid-cols-2 gap-2 mt-4">
            {testDistributionData.map((item) => (
              <div key={item.name} className="flex items-center space-x-2">
                <div
                  className="w-3 h-3 rounded-full"
                  style={{ backgroundColor: item.color }}
                ></div>
                <span className="text-sm text-slate-300">{item.name}</span>
                <span className="text-sm text-slate-400">{item.value}%</span>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Performance Trend */}
        <motion.div
          className="card p-6"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">📈 Performance Trend</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={performanceData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.1)" />
              <XAxis dataKey="time" stroke="#94a3b8" fontSize={12} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip
                contentStyle={{
                  backgroundColor: 'rgba(15, 23, 42, 0.9)',
                  border: '1px solid rgba(148, 163, 184, 0.3)',
                  borderRadius: '8px',
                  color: 'white'
                }}
              />
              <Line
                type="monotone"
                dataKey="score"
                stroke="#3b82f6"
                strokeWidth={3}
                dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                activeDot={{ r: 6, stroke: '#3b82f6', strokeWidth: 2 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Healing Activity */}
        <motion.div
          className="card p-6"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">🔧 Healing Activity</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={healingData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.1)" />
              <XAxis dataKey="category" stroke="#94a3b8" fontSize={10} angle={-45} textAnchor="end" height={60} />
              <YAxis stroke="#94a3b8" fontSize={12} />
              <Tooltip
                contentStyle={{
                  backgroundColor: 'rgba(15, 23, 42, 0.9)',
                  border: '1px solid rgba(148, 163, 184, 0.3)',
                  borderRadius: '8px',
                  color: 'white'
                }}
              />
              <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Real-time Updates Stream */}
      <motion.div
        className="card p-6"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.5 }}
      >
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-bold text-white">🔄 Real-time Activity Stream</h3>
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
            <span className="text-sm text-green-400">Live Updates</span>
          </div>
        </div>
        
        <div className="space-y-2 max-h-64 overflow-auto">
          {realtimeUpdates.map((update, index) => (
            <motion.div
              key={`${update.timestamp}-${index}`}
              className={`p-3 rounded-lg border-l-4 ${
                update.severity === 'success'
                  ? 'bg-green-900/10 border-green-400'
                  : update.severity === 'warning'
                  ? 'bg-yellow-900/10 border-yellow-400'
                  : 'bg-blue-900/10 border-blue-400'
              }`}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3 }}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <p className="text-sm text-white">{update.message}</p>
                  <p className="text-xs text-slate-400 mt-1">
                    {new Date(update.timestamp).toLocaleTimeString()}
                  </p>
                </div>
                {update.details.confidence && (
                  <div className="ml-4">
                    <span className="text-xs bg-blue-600/20 text-blue-300 px-2 py-1 rounded-full">
                      {Math.round(update.details.confidence * 100)}% confidence
                    </span>
                  </div>
                )}
              </div>
            </motion.div>
          ))}
          
          {realtimeUpdates.length === 0 && (
            <div className="text-center text-slate-400 py-8">
              <div className="text-4xl mb-2">🤖</div>
              <p>Waiting for agent activity...</p>
            </div>
          )}
        </div>
      </motion.div>
    </div>
  );
};

export default MainDashboard;
