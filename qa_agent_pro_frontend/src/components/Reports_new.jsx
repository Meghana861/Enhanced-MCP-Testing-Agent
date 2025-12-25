import React, { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, LineChart, Line
} from 'recharts';
import {
  Shield, AlertTriangle, CheckCircle, XCircle, Clock, 
  TrendingUp, Filter, Search, Download, Eye, Bug,
  Image, FileText, ChevronDown, ChevronUp, Play
} from 'lucide-react';

const Reports = () => {
  const [selectedView, setSelectedView] = useState('business');
  const [selectedTest, setSelectedTest] = useState(null);
  const [filterPriority, setFilterPriority] = useState('all');
  const [filterStatus, setFilterStatus] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [sortField, setSortField] = useState('name');
  const [sortDirection, setSortDirection] = useState('asc');

  // Mock data for comprehensive reporting
  const reportData = {
    overallHealth: 87,
    totalTests: 156,
    passed: 136,
    failed: 12,
    skipped: 8,
    duration: '14:32',
    criticalIssues: 3
  };

  const priorityBreakdown = [
    { priority: 'High', passed: 28, failed: 3, total: 31 },
    { priority: 'Medium', passed: 67, failed: 6, total: 73 },
    { priority: 'Basic', passed: 41, failed: 3, total: 44 }
  ];

  const pieChartData = [
    { name: 'Passed', value: reportData.passed, color: '#10B981' },
    { name: 'Failed', value: reportData.failed, color: '#EF4444' },
    { name: 'Skipped', value: reportData.skipped, color: '#F59E0B' }
  ];

  const criticalIssues = [
    {
      id: 1,
      testName: 'Payment Gateway Integration',
      impact: 'Critical - Blocks revenue generation',
      recommendation: 'Update payment API endpoints',
      priority: 'High',
      category: 'E-commerce'
    },
    {
      id: 2,
      testName: 'User Authentication Flow',
      impact: 'High - Prevents user login',
      recommendation: 'Fix OAuth token validation',
      priority: 'High',
      category: 'Security'
    },
    {
      id: 3,
      testName: 'Database Connection Pool',
      impact: 'Medium - Performance degradation',
      recommendation: 'Increase connection timeout',
      priority: 'High',
      category: 'Infrastructure'
    }
  ];

  const testCases = [
    {
      id: 1,
      name: 'Payment Gateway Integration',
      category: 'E-commerce',
      priority: 'High',
      status: 'Failed',
      duration: '2:34',
      rootCause: 'API endpoint returned 502 Bad Gateway error',
      suggestedFix: 'Update payment gateway URL and add retry mechanism',
      screenshot: '/api/screenshots/payment-failure.png',
      stackTrace: `PaymentError: Gateway timeout at line 142
  at PaymentProcessor.processPayment (payment.js:142:15)
  at CheckoutFlow.completeOrder (checkout.js:89:12)
  at async TestRunner.executeTest (runner.js:234:8)`,
      logs: [
        { timestamp: '14:32:15', level: 'INFO', message: 'Starting payment gateway test' },
        { timestamp: '14:32:18', level: 'DEBUG', message: 'Sending payment request to gateway' },
        { timestamp: '14:32:22', level: 'ERROR', message: 'Gateway returned 502 error' },
        { timestamp: '14:32:23', level: 'FAIL', message: 'Test failed - payment processing failed' }
      ]
    },
    {
      id: 2,
      name: 'User Registration Flow',
      category: 'Authentication',
      priority: 'High',
      status: 'Passed',
      duration: '1:45',
      rootCause: null,
      suggestedFix: null,
      screenshot: null,
      stackTrace: null,
      logs: [
        { timestamp: '14:28:10', level: 'INFO', message: 'Starting user registration test' },
        { timestamp: '14:28:12', level: 'DEBUG', message: 'Filling registration form' },
        { timestamp: '14:28:15', level: 'SUCCESS', message: 'User successfully registered' }
      ]
    },
    {
      id: 3,
      name: 'Search Functionality',
      category: 'Core Features',
      priority: 'Medium',
      status: 'Failed',
      duration: '0:58',
      rootCause: 'Search index not properly updated',
      suggestedFix: 'Rebuild search index and optimize query performance',
      screenshot: '/api/screenshots/search-failure.png',
      stackTrace: `SearchError: Index not found
  at SearchEngine.query (search.js:67:10)
  at SearchPage.performSearch (searchPage.js:45:8)`,
      logs: [
        { timestamp: '14:30:45', level: 'INFO', message: 'Starting search functionality test' },
        { timestamp: '14:30:47', level: 'DEBUG', message: 'Entering search term: "laptop"' },
        { timestamp: '14:30:50', level: 'ERROR', message: 'Search index not found' }
      ]
    },
    {
      id: 4,
      name: 'Product Catalog Loading',
      category: 'Performance',
      priority: 'Medium',
      status: 'Passed',
      duration: '3:12',
      rootCause: null,
      suggestedFix: null,
      screenshot: null,
      stackTrace: null,
      logs: [
        { timestamp: '14:25:30', level: 'INFO', message: 'Starting catalog loading test' },
        { timestamp: '14:25:35', level: 'DEBUG', message: 'Loading product categories' },
        { timestamp: '14:25:42', level: 'SUCCESS', message: 'Catalog loaded successfully' }
      ]
    },
    {
      id: 5,
      name: 'Email Notification System',
      category: 'Communication',
      priority: 'Basic',
      status: 'Skipped',
      duration: '0:00',
      rootCause: 'Test skipped due to email service maintenance',
      suggestedFix: 'Reschedule test after maintenance window',
      screenshot: null,
      stackTrace: null,
      logs: [
        { timestamp: '14:35:00', level: 'INFO', message: 'Email notification test scheduled' },
        { timestamp: '14:35:01', level: 'WARN', message: 'Email service in maintenance mode' },
        { timestamp: '14:35:02', level: 'SKIP', message: 'Test skipped - service unavailable' }
      ]
    }
  ];

  const filteredTests = useMemo(() => {
    return testCases
      .filter(test => {
        if (filterPriority !== 'all' && test.priority !== filterPriority) return false;
        if (filterStatus !== 'all' && test.status !== filterStatus) return false;
        if (searchTerm && !test.name.toLowerCase().includes(searchTerm.toLowerCase())) return false;
        return true;
      })
      .sort((a, b) => {
        const aValue = a[sortField];
        const bValue = b[sortField];
        if (sortDirection === 'asc') {
          return aValue > bValue ? 1 : -1;
        } else {
          return aValue < bValue ? 1 : -1;
        }
      });
  }, [testCases, filterPriority, filterStatus, searchTerm, sortField, sortDirection]);

  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('asc');
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'Passed':
        return <CheckCircle className="h-5 w-5 text-green-500" />;
      case 'Failed':
        return <XCircle className="h-5 w-5 text-red-500" />;
      case 'Skipped':
        return <Clock className="h-5 w-5 text-yellow-500" />;
      default:
        return null;
    }
  };

  const getPriorityBadge = (priority) => {
    const colors = {
      High: 'bg-red-100 text-red-800 border-red-200',
      Medium: 'bg-yellow-100 text-yellow-800 border-yellow-200',
      Basic: 'bg-blue-100 text-blue-800 border-blue-200'
    };
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium border ${colors[priority]}`}>
        {priority}
      </span>
    );
  };

  const BusinessSummary = () => (
    <div className="space-y-6">
      {/* Overall Health Score */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="text-center">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Overall Health Score</h3>
          <div className="relative w-32 h-32 mx-auto mb-4">
            <svg className="w-32 h-32 transform -rotate-90" viewBox="0 0 120 120">
              <circle
                cx="60"
                cy="60"
                r="50"
                fill="none"
                stroke="#E5E7EB"
                strokeWidth="8"
              />
              <circle
                cx="60"
                cy="60"
                r="50"
                fill="none"
                stroke="#10B981"
                strokeWidth="8"
                strokeDasharray={`${reportData.overallHealth * 3.14} 314`}
                strokeLinecap="round"
              />
            </svg>
            <div className="absolute inset-0 flex items-center justify-center">
              <span className="text-3xl font-bold text-gray-900">{reportData.overallHealth}%</span>
            </div>
          </div>
          <div className="grid grid-cols-3 gap-4 text-sm">
            <div>
              <div className="text-gray-500">Total Tests</div>
              <div className="font-semibold text-gray-900">{reportData.totalTests}</div>
            </div>
            <div>
              <div className="text-gray-500">Duration</div>
              <div className="font-semibold text-gray-900">{reportData.duration}</div>
            </div>
            <div>
              <div className="text-gray-500">Critical Issues</div>
              <div className="font-semibold text-red-600">{reportData.criticalIssues}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Pass/Fail/Skipped Chart */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Test Results Distribution</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={pieChartData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
              >
                {pieChartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="flex justify-center space-x-6 mt-4">
          {pieChartData.map((item) => (
            <div key={item.name} className="flex items-center">
              <div 
                className="w-3 h-3 rounded-full mr-2"
                style={{ backgroundColor: item.color }}
              />
              <span className="text-sm text-gray-600">{item.name}: {item.value}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Priority Breakdown */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Priority Breakdown</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={priorityBreakdown}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="priority" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="passed" stackId="a" fill="#10B981" name="Passed" />
              <Bar dataKey="failed" stackId="a" fill="#EF4444" name="Failed" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Critical Issues Table */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Critical Issues</h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="text-left py-3 px-4 font-medium text-gray-900">Test Name</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">Business Impact</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">Recommended Action</th>
                <th className="text-left py-3 px-4 font-medium text-gray-900">Category</th>
              </tr>
            </thead>
            <tbody>
              {criticalIssues.map((issue) => (
                <tr key={issue.id} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="py-3 px-4 text-gray-900">{issue.testName}</td>
                  <td className="py-3 px-4 text-gray-600">{issue.impact}</td>
                  <td className="py-3 px-4 text-gray-600">{issue.recommendation}</td>
                  <td className="py-3 px-4">
                    <span className="px-2 py-1 bg-gray-100 text-gray-800 rounded text-sm">
                      {issue.category}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const DetailedReport = () => (
    <div className="space-y-6">
      {/* Filters and Search */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <div className="flex flex-wrap gap-4 items-center">
          <div className="flex-1 min-w-64">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search test cases..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>
          </div>
          <select
            value={filterPriority}
            onChange={(e) => setFilterPriority(e.target.value)}
            className="px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="all">All Priorities</option>
            <option value="High">High Priority</option>
            <option value="Medium">Medium Priority</option>
            <option value="Basic">Basic Priority</option>
          </select>
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="px-4 py-2 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
          >
            <option value="all">All Status</option>
            <option value="Passed">Passed</option>
            <option value="Failed">Failed</option>
            <option value="Skipped">Skipped</option>
          </select>
          <button className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors">
            <Download className="h-4 w-4 mr-2" />
            Export
          </button>
        </div>
      </div>

      {/* Test Cases Table */}
      <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th 
                  className="text-left py-4 px-6 font-medium text-gray-900 cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('name')}
                >
                  <div className="flex items-center">
                    Test Name
                    {sortField === 'name' && (
                      sortDirection === 'asc' ? <ChevronUp className="h-4 w-4 ml-1" /> : <ChevronDown className="h-4 w-4 ml-1" />
                    )}
                  </div>
                </th>
                <th 
                  className="text-left py-4 px-6 font-medium text-gray-900 cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('category')}
                >
                  <div className="flex items-center">
                    Category
                    {sortField === 'category' && (
                      sortDirection === 'asc' ? <ChevronUp className="h-4 w-4 ml-1" /> : <ChevronDown className="h-4 w-4 ml-1" />
                    )}
                  </div>
                </th>
                <th 
                  className="text-left py-4 px-6 font-medium text-gray-900 cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('priority')}
                >
                  <div className="flex items-center">
                    Priority
                    {sortField === 'priority' && (
                      sortDirection === 'asc' ? <ChevronUp className="h-4 w-4 ml-1" /> : <ChevronDown className="h-4 w-4 ml-1" />
                    )}
                  </div>
                </th>
                <th 
                  className="text-left py-4 px-6 font-medium text-gray-900 cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('status')}
                >
                  <div className="flex items-center">
                    Status
                    {sortField === 'status' && (
                      sortDirection === 'asc' ? <ChevronUp className="h-4 w-4 ml-1" /> : <ChevronDown className="h-4 w-4 ml-1" />
                    )}
                  </div>
                </th>
                <th 
                  className="text-left py-4 px-6 font-medium text-gray-900 cursor-pointer hover:bg-gray-100"
                  onClick={() => handleSort('duration')}
                >
                  <div className="flex items-center">
                    Duration
                    {sortField === 'duration' && (
                      sortDirection === 'asc' ? <ChevronUp className="h-4 w-4 ml-1" /> : <ChevronDown className="h-4 w-4 ml-1" />
                    )}
                  </div>
                </th>
                <th className="text-left py-4 px-6 font-medium text-gray-900">Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredTests.map((test) => (
                <tr key={test.id} className="border-b border-gray-100 hover:bg-gray-50">
                  <td className="py-4 px-6 text-gray-900 font-medium">{test.name}</td>
                  <td className="py-4 px-6 text-gray-600">{test.category}</td>
                  <td className="py-4 px-6">{getPriorityBadge(test.priority)}</td>
                  <td className="py-4 px-6">
                    <div className="flex items-center">
                      {getStatusIcon(test.status)}
                      <span className="ml-2 text-gray-900">{test.status}</span>
                    </div>
                  </td>
                  <td className="py-4 px-6 text-gray-600">{test.duration}</td>
                  <td className="py-4 px-6">
                    <button
                      onClick={() => setSelectedTest(test)}
                      className="flex items-center px-3 py-1 bg-blue-100 text-blue-700 rounded-lg hover:bg-blue-200 transition-colors"
                    >
                      <Eye className="h-4 w-4 mr-1" />
                      View Details
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );

  const TestDetailModal = ({ test, onClose }) => (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
        onClick={onClose}
      >
        <motion.div
          initial={{ scale: 0.95, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          exit={{ scale: 0.95, opacity: 0 }}
          className="bg-white rounded-xl shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden"
          onClick={(e) => e.stopPropagation()}
        >
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-xl font-semibold text-gray-900">{test.name}</h2>
                <div className="flex items-center space-x-4 mt-2">
                  <div className="flex items-center">
                    {getStatusIcon(test.status)}
                    <span className="ml-2 text-gray-900">{test.status}</span>
                  </div>
                  {getPriorityBadge(test.priority)}
                  <span className="text-gray-500">Duration: {test.duration}</span>
                </div>
              </div>
              <button
                onClick={onClose}
                className="text-gray-400 hover:text-gray-600 transition-colors"
              >
                <XCircle className="h-6 w-6" />
              </button>
            </div>
          </div>

          <div className="p-6 overflow-y-auto max-h-[calc(90vh-140px)]">
            {test.status === 'Failed' && (
              <div className="space-y-6">
                {/* Failure Analysis */}
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <h3 className="font-semibold text-red-900 mb-2 flex items-center">
                    <Bug className="h-5 w-5 mr-2" />
                    Root Cause Analysis
                  </h3>
                  <p className="text-red-800">{test.rootCause}</p>
                </div>

                {/* Suggested Fix */}
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h3 className="font-semibold text-blue-900 mb-2 flex items-center">
                    <Shield className="h-5 w-5 mr-2" />
                    Suggested Fix
                  </h3>
                  <p className="text-blue-800">{test.suggestedFix}</p>
                </div>

                {/* Screenshot */}
                {test.screenshot && (
                  <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                    <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
                      <Image className="h-5 w-5 mr-2" />
                      Failure Screenshot
                    </h3>
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <div className="w-full h-64 bg-gradient-to-br from-gray-100 to-gray-200 rounded-lg flex items-center justify-center">
                        <div className="text-center text-gray-500">
                          <Image className="h-12 w-12 mx-auto mb-2" />
                          <p>Screenshot would be displayed here</p>
                          <p className="text-sm">{test.screenshot}</p>
                        </div>
                      </div>
                    </div>
                  </div>
                )}

                {/* Stack Trace */}
                {test.stackTrace && (
                  <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                    <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
                      <FileText className="h-5 w-5 mr-2" />
                      Stack Trace
                    </h3>
                    <pre className="bg-gray-900 text-green-400 p-4 rounded-lg text-sm overflow-x-auto">
                      {test.stackTrace}
                    </pre>
                  </div>
                )}
              </div>
            )}

            {/* Execution Logs */}
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4 mt-6">
              <h3 className="font-semibold text-gray-900 mb-3 flex items-center">
                <FileText className="h-5 w-5 mr-2" />
                Execution Logs
              </h3>
              <div className="bg-gray-900 text-green-400 p-4 rounded-lg max-h-64 overflow-y-auto">
                {test.logs.map((log, index) => (
                  <div key={index} className="mb-1 font-mono text-sm">
                    <span className="text-gray-500">[{log.timestamp}]</span>
                    <span className={`ml-2 ${
                      log.level === 'ERROR' || log.level === 'FAIL' ? 'text-red-400' :
                      log.level === 'WARN' || log.level === 'SKIP' ? 'text-yellow-400' :
                      log.level === 'SUCCESS' ? 'text-green-400' : 'text-blue-400'
                    }`}>
                      {log.level}
                    </span>
                    <span className="ml-2 text-gray-300">{log.message}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </AnimatePresence>
  );

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto p-6">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Test Reports</h1>
          <p className="text-gray-600">Comprehensive testing insights for stakeholders and technical teams</p>
        </div>

        {/* View Toggle */}
        <div className="mb-6">
          <div className="bg-white rounded-lg border border-gray-200 p-1 inline-flex">
            <button
              onClick={() => setSelectedView('business')}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                selectedView === 'business'
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Business Summary
            </button>
            <button
              onClick={() => setSelectedView('detailed')}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                selectedView === 'detailed'
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              Detailed QA Report
            </button>
          </div>
        </div>

        {/* Content */}
        <AnimatePresence mode="wait">
          <motion.div
            key={selectedView}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.2 }}
          >
            {selectedView === 'business' ? <BusinessSummary /> : <DetailedReport />}
          </motion.div>
        </AnimatePresence>

        {/* Test Detail Modal */}
        {selectedTest && (
          <TestDetailModal
            test={selectedTest}
            onClose={() => setSelectedTest(null)}
          />
        )}
      </div>
    </div>
  );
};

export default Reports;
