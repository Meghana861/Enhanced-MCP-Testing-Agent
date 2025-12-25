import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts';

const AnalyticsView = () => {
  const [timeRange, setTimeRange] = useState('7d');
  const [analyticsData, setAnalyticsData] = useState({});

  useEffect(() => {
    // Simulate loading analytics data based on time range
    const generateData = () => {
      const data = {
        testExecution: [],
        healingTrends: [],
        performanceMetrics: [],
        testTypes: [
          { name: 'Functional', value: 450, color: '#3b82f6' },
          { name: 'UI/Visual', value: 280, color: '#8b5cf6' },
          { name: 'API', value: 320, color: '#10b981' },
          { name: 'Performance', value: 150, color: '#f59e0b' },
          { name: 'Security', value: 75, color: '#ef4444' }
        ],
        healingStrategies: [
          { strategy: 'Locator Fixes', count: 45, success: 42, efficiency: 93 },
          { strategy: 'Timeout Optimization', count: 28, success: 26, efficiency: 93 },
          { strategy: 'Retry Logic', count: 35, success: 33, efficiency: 94 },
          { strategy: 'Performance Tuning', count: 18, success: 17, efficiency: 94 },
          { strategy: 'Network Resilience', count: 22, success: 21, efficiency: 95 }
        ]
      };

      // Generate time-series data based on selected range
      const days = timeRange === '24h' ? 1 : timeRange === '7d' ? 7 : 30;
      
      for (let i = days - 1; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        
        data.testExecution.push({
          date: date.toISOString().split('T')[0],
          passed: Math.floor(Math.random() * 50) + 100,
          failed: Math.floor(Math.random() * 10) + 5,
          healed: Math.floor(Math.random() * 8) + 2,
          discovered: Math.floor(Math.random() * 5) + 1
        });

        data.healingTrends.push({
          date: date.toISOString().split('T')[0],
          healingActions: Math.floor(Math.random() * 10) + 5,
          successRate: Math.floor(Math.random() * 10) + 90,
          timeSaved: Math.floor(Math.random() * 3) + 2
        });

        data.performanceMetrics.push({
          date: date.toISOString().split('T')[0],
          avgResponseTime: Math.floor(Math.random() * 200) + 300,
          errorRate: Math.random() * 2 + 1,
          throughput: Math.floor(Math.random() * 50) + 200
        });
      }

      setAnalyticsData(data);
    };

    generateData();
  }, [timeRange]);

  const MetricCard = ({ title, value, change, changeType, icon, color }) => (
    <motion.div
      className="card p-6"
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      <div className="flex items-center justify-between mb-4">
        <div className="text-2xl">{icon}</div>
        <div className={`text-sm px-2 py-1 rounded-full ${
          changeType === 'positive' ? 'bg-green-900/20 text-green-400' : 
          changeType === 'negative' ? 'bg-red-900/20 text-red-400' : 
          'bg-slate-900/20 text-slate-400'
        }`}>
          {changeType === 'positive' ? '↗' : changeType === 'negative' ? '↘' : '→'} {change}
        </div>
      </div>
      <div className={`text-3xl font-bold ${color} mb-1`}>{value}</div>
      <div className="text-sm text-slate-400">{title}</div>
    </motion.div>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">📊 Analytics Dashboard</h1>
          <p className="text-slate-400 mt-1">
            Deep insights into your autonomous testing system performance
          </p>
        </div>
        
        {/* Time Range Selector */}
        <div className="flex items-center space-x-2">
          {['24h', '7d', '30d'].map((range) => (
            <motion.button
              key={range}
              onClick={() => setTimeRange(range)}
              className={`px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                timeRange === range
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              {range}
            </motion.button>
          ))}
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          title="Total Tests Executed"
          value="12,847"
          change="+15.3%"
          changeType="positive"
          icon="🧪"
          color="text-blue-400"
        />
        <MetricCard
          title="Healing Success Rate"
          value="94.2%"
          change="+2.1%"
          changeType="positive"
          icon="🔧"
          color="text-green-400"
        />
        <MetricCard
          title="Time Saved (Hours)"
          value="127.5"
          change="+28.7%"
          changeType="positive"
          icon="⏱️"
          color="text-purple-400"
        />
        <MetricCard
          title="Cost Reduction"
          value="$85.2K"
          change="+18.5%"
          changeType="positive"
          icon="💰"
          color="text-orange-400"
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Test Execution Trends */}
        <motion.div
          className="card p-6"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.1 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">📈 Test Execution Trends</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={analyticsData.testExecution || []}>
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
              <Area
                type="monotone"
                dataKey="passed"
                stackId="1"
                stroke="#22c55e"
                fill="#22c55e"
                fillOpacity={0.6}
                name="Passed"
              />
              <Area
                type="monotone"
                dataKey="failed"
                stackId="1"
                stroke="#ef4444"
                fill="#ef4444"
                fillOpacity={0.6}
                name="Failed"
              />
              <Area
                type="monotone"
                dataKey="healed"
                stackId="1"
                stroke="#3b82f6"
                fill="#3b82f6"
                fillOpacity={0.6}
                name="Healed"
              />
            </AreaChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Healing Performance */}
        <motion.div
          className="card p-6"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">🔧 Healing Performance</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={analyticsData.healingTrends || []}>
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
              <Line
                type="monotone"
                dataKey="healingActions"
                stroke="#8b5cf6"
                strokeWidth={3}
                dot={{ fill: '#8b5cf6', strokeWidth: 2, r: 4 }}
                name="Healing Actions"
              />
              <Line
                type="monotone"
                dataKey="successRate"
                stroke="#10b981"
                strokeWidth={3}
                dot={{ fill: '#10b981', strokeWidth: 2, r: 4 }}
                name="Success Rate %"
              />
            </LineChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Detailed Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Test Type Distribution */}
        <motion.div
          className="card p-6"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.3 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">🧪 Test Type Distribution</h3>
          <ResponsiveContainer width="100%" height={250}>
            <PieChart>
              <Pie
                data={analyticsData.testTypes || []}
                cx="50%"
                cy="50%"
                innerRadius={50}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
              >
                {(analyticsData.testTypes || []).map((entry, index) => (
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
          <div className="grid grid-cols-1 gap-2 mt-4">
            {(analyticsData.testTypes || []).map((item) => (
              <div key={item.name} className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div
                    className="w-3 h-3 rounded-full"
                    style={{ backgroundColor: item.color }}
                  ></div>
                  <span className="text-sm text-slate-300">{item.name}</span>
                </div>
                <span className="text-sm text-slate-400">{item.value}</span>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Healing Strategy Effectiveness */}
        <motion.div
          className="card p-6 lg:col-span-2"
          initial={{ y: 20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          <h3 className="text-lg font-bold text-white mb-4">🎯 Healing Strategy Effectiveness</h3>
          <div className="space-y-4">
            {(analyticsData.healingStrategies || []).map((strategy, index) => (
              <div key={strategy.strategy} className="bg-slate-800/30 rounded-lg p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium text-white">{strategy.strategy}</span>
                  <div className="flex items-center space-x-4 text-sm">
                    <span className="text-slate-400">
                      {strategy.success}/{strategy.count} attempts
                    </span>
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      strategy.efficiency >= 95 ? 'bg-green-900/20 text-green-400' :
                      strategy.efficiency >= 90 ? 'bg-blue-900/20 text-blue-400' :
                      'bg-yellow-900/20 text-yellow-400'
                    }`}>
                      {strategy.efficiency}% efficient
                    </span>
                  </div>
                </div>
                <div className="w-full bg-slate-700 rounded-full h-2">
                  <motion.div
                    className={`h-2 rounded-full ${
                      strategy.efficiency >= 95 ? 'bg-green-400' :
                      strategy.efficiency >= 90 ? 'bg-blue-400' :
                      'bg-yellow-400'
                    }`}
                    initial={{ width: 0 }}
                    animate={{ width: `${strategy.efficiency}%` }}
                    transition={{ duration: 1, delay: index * 0.1 }}
                  />
                </div>
              </div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Performance Metrics */}
      <motion.div
        className="card p-6"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.5 }}
      >
        <h3 className="text-lg font-bold text-white mb-4">⚡ Performance Metrics</h3>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={analyticsData.performanceMetrics || []}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(148, 163, 184, 0.1)" />
            <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
            <YAxis yAxisId="left" stroke="#94a3b8" fontSize={12} />
            <YAxis yAxisId="right" orientation="right" stroke="#94a3b8" fontSize={12} />
            <Tooltip
              contentStyle={{
                backgroundColor: 'rgba(15, 23, 42, 0.9)',
                border: '1px solid rgba(148, 163, 184, 0.3)',
                borderRadius: '8px',
                color: 'white'
              }}
            />
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="avgResponseTime"
              stroke="#3b82f6"
              strokeWidth={2}
              dot={{ fill: '#3b82f6', strokeWidth: 2, r: 3 }}
              name="Avg Response Time (ms)"
            />
            <Line
              yAxisId="right"
              type="monotone"
              dataKey="errorRate"
              stroke="#ef4444"
              strokeWidth={2}
              dot={{ fill: '#ef4444', strokeWidth: 2, r: 3 }}
              name="Error Rate (%)"
            />
            <Line
              yAxisId="left"
              type="monotone"
              dataKey="throughput"
              stroke="#10b981"
              strokeWidth={2}
              dot={{ fill: '#10b981', strokeWidth: 2, r: 3 }}
              name="Throughput (req/min)"
            />
          </LineChart>
        </ResponsiveContainer>
      </motion.div>

      {/* AI Insights Summary */}
      <motion.div
        className="card p-6"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5, delay: 0.6 }}
      >
        <h3 className="text-lg font-bold text-white mb-4">🧠 AI-Generated Insights</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            {
              icon: '🎯',
              title: 'High Impact Finding',
              description: 'Payment flow tests show 40% improvement after implementing robust locator strategies',
              action: 'Apply similar patterns to checkout flow',
              confidence: 92
            },
            {
              icon: '⚡',
              title: 'Performance Opportunity',
              description: 'API response times can be optimized by 25% with adaptive timeout strategies',
              action: 'Implement smart timeout adjustment',
              confidence: 88
            },
            {
              icon: '🔮',
              title: 'Predictive Alert',
              description: 'Based on patterns, login tests may need healing within 2-3 days',
              action: 'Proactive locator update recommended',
              confidence: 76
            }
          ].map((insight, index) => (
            <div key={index} className="bg-slate-800/30 rounded-lg p-4 border border-slate-600/30">
              <div className="flex items-start space-x-3">
                <div className="text-2xl">{insight.icon}</div>
                <div className="flex-1">
                  <h4 className="font-semibold text-white mb-1">{insight.title}</h4>
                  <p className="text-sm text-slate-300 mb-2">{insight.description}</p>
                  <p className="text-sm text-blue-400 mb-2">
                    💡 {insight.action}
                  </p>
                  <div className="flex items-center justify-between">
                    <span className="text-xs text-slate-400">
                      AI Confidence: {insight.confidence}%
                    </span>
                    <button className="text-xs text-blue-400 hover:text-blue-300">
                      Apply →
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </motion.div>
    </div>
  );
};

export default AnalyticsView;
