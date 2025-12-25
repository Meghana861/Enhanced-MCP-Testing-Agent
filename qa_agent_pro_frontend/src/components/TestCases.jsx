import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  PlayCircle,
  PauseCircle,
  CheckCircle,
  XCircle,
  Clock,
  Filter,
  Search,
  ChevronDown,
  ChevronRight,
  Tag,
  AlertTriangle,
  FileText,
  Zap,
  Eye,
  Download
} from 'lucide-react';
import APIService from '../api/APIService';

const TestCases = () => {
  const [testCases, setTestCases] = useState([]);
  const [statistics, setStatistics] = useState({
    total: 0,
    passed: 0,
    failed: 0,
    not_run: 0,
    categories: [],
    priorities: []
  });
  const [testSuite, setTestSuite] = useState({});
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedPriority, setSelectedPriority] = useState('All');
  const [selectedStatus, setSelectedStatus] = useState('All');
  const [searchTerm, setSearchTerm] = useState('');
  const [expandedGroups, setExpandedGroups] = useState(new Set(['Functional']));

  // Fetch test cases from backend with smart caching
  const fetchTestCases = async (forceRefresh = false) => {
    try {
      // Only show loading on initial load or forced refresh
      if (testCases.length === 0 || forceRefresh) {
        setLoading(true);
      }
      
      console.log('🔄 Fetching test cases from backend...');
      
      // Use APIService for consistent backend communication
      const data = await APIService.getTestCases();
      console.log('✅ Test cases received:', data);
      
      if (data && data.testCases) {
        // Only update if data has actually changed
        const newTestCasesCount = data.testCases.length;
        const currentTestCasesCount = testCases.length;
        
        // Smart update - only re-render if there are actual changes
        if (newTestCasesCount !== currentTestCasesCount || forceRefresh || testCases.length === 0) {
          setTestCases(data.testCases);
          setStatistics(data.statistics || {
            total: data.testCases.length,
            passed: data.testCases.filter(tc => tc.status === 'Passed').length,
            failed: data.testCases.filter(tc => tc.status === 'Failed').length,
            not_run: data.testCases.filter(tc => tc.status === 'Not Run').length,
            categories: [...new Set(data.testCases.map(tc => tc.category))],
            priorities: [...new Set(data.testCases.map(tc => tc.priority))]
          });
          setTestSuite(data.testSuite || {
            name: "Generated Test Suite",
            description: "AI-generated comprehensive test suite",
            targetUrl: data.testCases[0]?.target_url || ""
          });
          console.log(`📊 Updated with ${data.testCases.length} real test cases`);
        } else {
          console.log('📊 No changes detected, skipping update');
        }
      } else {
        // No test cases available - reset to empty state
        console.log('ℹ️ No test cases available from backend');
        setTestCases([]);
        setStatistics({
          total: 0,
          passed: 0,
          failed: 0,
          not_run: 0,
          categories: [],
          priorities: []
        });
        setTestSuite(data.testSuite || {
          name: "No Test Suite Available",
          description: "Generate test cases using the Dynamic Generator",
          targetUrl: ""
        });
      }
    } catch (error) {
      console.error('❌ Failed to fetch test cases:', error);
      // Graceful fallback - empty state
      setTestCases([]);
      setStatistics({
        total: 0,
        passed: 0,
        failed: 0,
        not_run: 0,
        categories: [],
        priorities: []
      });
      setTestSuite({
        name: "Backend Connection Error", 
        description: "Unable to connect to backend server. Please ensure the backend is running.",
        targetUrl: ""
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTestCases(true); // Initial fetch with loading
    
    // Much less aggressive polling - every 30 seconds instead of 5
    // This reduces server load and prevents constant blinking
    const interval = setInterval(() => fetchTestCases(false), 30000);
    return () => clearInterval(interval);
  }, []);

  // Execute test case
  const executeTestCase = async (testCaseId) => {
    try {
      console.log(`Executing test case: ${testCaseId}`);
      
      const response = await fetch(`/api/test/execute/${testCaseId}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        console.log('Test execution started:', data);
        
        // Update the test case status immediately
        setTestCases(prevCases => 
          prevCases.map(tc => 
            tc.id === testCaseId ? { ...tc, status: 'Running' } : tc
          )
        );
        
        // Refresh test cases after a short delay to get updated status
        setTimeout(fetchTestCases, 2000);
      } else {
        console.error('Failed to execute test case:', response.status);
      }
    } catch (error) {
      console.error('Test execution error:', error);
    }
  };

  // Execute all test cases
  const executeAllTestCases = async () => {
    try {
      console.log('Executing all test cases');
      
      const response = await fetch('/api/test/execute-all', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      });
      
      if (response.ok) {
        const data = await response.json();
        console.log('Batch execution started:', data);
        
        // Update all test cases status to running
        setTestCases(prevCases => 
          prevCases.map(tc => ({ ...tc, status: 'Running' }))
        );
        
        // Refresh test cases periodically during execution
        const refreshInterval = setInterval(fetchTestCases, 2000);
        setTimeout(() => clearInterval(refreshInterval), 30000); // Stop after 30 seconds
      } else {
        console.error('Failed to execute all test cases:', response.status);
      }
    } catch (error) {
      console.error('Batch execution error:', error);
    }
  };

  // Filter test cases
  const filteredTestCases = testCases.filter(testCase => {
    const matchesCategory = selectedCategory === 'All' || testCase.category === selectedCategory;
    const matchesPriority = selectedPriority === 'All' || testCase.priority === selectedPriority;
    const matchesStatus = selectedStatus === 'All' || testCase.status === selectedStatus;
    const matchesSearch = searchTerm === '' || 
      testCase.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      testCase.description.toLowerCase().includes(searchTerm.toLowerCase());
    
    return matchesCategory && matchesPriority && matchesStatus && matchesSearch;
  });

  // Group test cases by category
  const groupedTestCases = filteredTestCases.reduce((groups, testCase) => {
    const category = testCase.category || 'Uncategorized';
    if (!groups[category]) {
      groups[category] = [];
    }
    groups[category].push(testCase);
    return groups;
  }, {});

  // Toggle group expansion
  const toggleGroup = (category) => {
    const newExpanded = new Set(expandedGroups);
    if (newExpanded.has(category)) {
      newExpanded.delete(category);
    } else {
      newExpanded.add(category);
    }
    setExpandedGroups(newExpanded);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="bg-white h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold text-gray-900">Test Cases</h2>
          <div className="flex items-center gap-2">
            {/* Show Generate button for mock test cases */}
            {testSuite.name === "Mock Test Suite" && (
              <motion.button
                onClick={() => window.dispatchEvent(new CustomEvent('switchTab', { detail: 'Dynamic Generator' }))}
                className="px-3 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700 flex items-center gap-1"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <Zap className="w-3 h-3" />
                Generate Real Test Cases
              </motion.button>
            )}
            
            <motion.button
              onClick={executeAllTestCases}
              className="px-3 py-1 bg-green-600 text-white text-xs rounded hover:bg-green-700 flex items-center gap-1"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              disabled={testCases.length === 0}
            >
              <PlayCircle className="w-3 h-3" />
              Execute All
            </motion.button>
            <motion.button
              onClick={fetchTestCases}
              className="p-1 hover:bg-gray-100 rounded"
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
            >
              <Zap className="w-4 h-4 text-gray-600" />
            </motion.button>
            <span className="text-xs text-gray-500">
              {filteredTestCases.length} of {testCases.length}
            </span>
          </div>
        </div>

        {/* Test Suite Info */}
        {testSuite.name && (
          <div className="mb-3 p-2 bg-blue-50 rounded-lg">
            <div className="text-sm font-medium text-blue-900">{testSuite.name}</div>
            <div className="text-xs text-blue-700">{testSuite.description}</div>
            {testSuite.targetUrl && (
              <div className="text-xs text-blue-600 mt-1">Target: {testSuite.targetUrl}</div>
            )}
          </div>
        )}

        {/* Search */}
        <div className="relative mb-3">
          <Search className="absolute left-2 top-1/2 transform -translate-y-1/2 text-gray-400 w-4 h-4" />
          <input
            type="text"
            placeholder="Search test cases..."
            className="w-full pl-8 pr-3 py-1 text-sm border border-gray-300 rounded-md focus:outline-none focus:ring-1 focus:ring-blue-500"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />
        </div>

        {/* Filters */}
        <div className="flex gap-2 text-xs">
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="px-2 py-1 border border-gray-300 rounded text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="All">All Categories</option>
            {statistics.categories?.map(cat => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
          
          <select
            value={selectedPriority}
            onChange={(e) => setSelectedPriority(e.target.value)}
            className="px-2 py-1 border border-gray-300 rounded text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="All">All Priorities</option>
            {statistics.priorities?.map(priority => (
              <option key={priority} value={priority}>{priority}</option>
            ))}
          </select>
          
          <select
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value)}
            className="px-2 py-1 border border-gray-300 rounded text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="All">All Status</option>
            <option value="Not Run">Not Run</option>
            <option value="Running">Running</option>
            <option value="Passed">Passed</option>
            <option value="Failed">Failed</option>
          </select>
        </div>
      </div>

      {/* Test Cases List */}
      <div className="flex-1 overflow-y-auto p-4">
        {Object.keys(groupedTestCases).length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            <FileText className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>No test cases found.</p>
            <p className="text-sm">Generate test cases using the Dynamic Generator.</p>
          </div>
        ) : (
          <div className="space-y-4">
            {Object.entries(groupedTestCases).map(([category, cases]) => (
              <div key={category} className="border border-gray-200 rounded-lg overflow-hidden">
                {/* Category Header */}
                <div
                  className="bg-gray-50 p-3 cursor-pointer hover:bg-gray-100 transition-colors"
                  onClick={() => toggleGroup(category)}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      {expandedGroups.has(category) ? (
                        <ChevronDown className="w-4 h-4 text-gray-600" />
                      ) : (
                        <ChevronRight className="w-4 h-4 text-gray-600" />
                      )}
                      <span className="font-medium text-gray-900">{category}</span>
                      <span className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
                        {cases.length}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Test Cases */}
                <AnimatePresence>
                  {expandedGroups.has(category) && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={{ duration: 0.2 }}
                      className="overflow-hidden"
                    >
                      <div className="divide-y divide-gray-200">
                        {cases.map((testCase) => (
                          <TestCaseItem
                            key={testCase.id}
                            testCase={testCase}
                            onExecute={() => executeTestCase(testCase.id)}
                          />
                        ))}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Test Case Item Component
const TestCaseItem = ({ testCase, onExecute }) => {
  const [expanded, setExpanded] = useState(false);

  const getStatusIcon = (status) => {
    switch (status) {
      case 'Passed':
        return <CheckCircle className="w-4 h-4 text-green-600" />;
      case 'Failed':
        return <XCircle className="w-4 h-4 text-red-600" />;
      case 'Running':
        return <Clock className="w-4 h-4 text-yellow-600 animate-spin" />;
      default:
        return <PauseCircle className="w-4 h-4 text-gray-400" />;
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'Passed':
        return 'bg-green-100 text-green-800';
      case 'Failed':
        return 'bg-red-100 text-red-800';
      case 'Running':
        return 'bg-yellow-100 text-yellow-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'High':
        return 'bg-red-100 text-red-800';
      case 'Medium':
        return 'bg-yellow-100 text-yellow-800';
      case 'Low':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <div className="p-4 hover:bg-gray-50 transition-colors">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            {getStatusIcon(testCase.status)}
            <h3 className="font-medium text-gray-900">{testCase.name}</h3>
            <span className={`px-2 py-1 text-xs rounded-full ${getStatusColor(testCase.status)}`}>
              {testCase.status}
            </span>
            <span className={`px-2 py-1 text-xs rounded-full ${getPriorityColor(testCase.priority)}`}>
              {testCase.priority}
            </span>
          </div>
          
          <p className="text-sm text-gray-600 mb-2">{testCase.description}</p>
          
          {testCase.tags && testCase.tags.length > 0 && (
            <div className="flex gap-1 mb-2">
              {testCase.tags.map((tag, index) => (
                <span key={index} className="flex items-center gap-1 px-2 py-1 bg-blue-50 text-blue-700 text-xs rounded">
                  <Tag className="w-3 h-3" />
                  {tag}
                </span>
              ))}
            </div>
          )}
        </div>
        
        <div className="flex items-center gap-2 ml-4">
          <motion.button
            onClick={() => setExpanded(!expanded)}
            className="p-1 hover:bg-gray-200 rounded"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
          >
            <Eye className="w-4 h-4 text-gray-600" />
          </motion.button>
          
          <motion.button
            onClick={onExecute}
            className="px-3 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700 flex items-center gap-1"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            disabled={testCase.status === 'Running'}
          >
            <PlayCircle className="w-3 h-3" />
            Execute
          </motion.button>
        </div>
      </div>

      {/* Expanded Details */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.2 }}
            className="mt-4 overflow-hidden"
          >
            <div className="border-t border-gray-200 pt-4">
              {testCase.steps && testCase.steps.length > 0 && (
                <div className="mb-4">
                  <h4 className="font-medium text-gray-900 mb-2">Test Steps:</h4>
                  <ol className="list-decimal list-inside space-y-1 text-sm text-gray-600">
                    {testCase.steps.map((step, index) => (
                      <li key={index}>{step}</li>
                    ))}
                  </ol>
                </div>
              )}
              
              {testCase.expectedResult && (
                <div className="mb-4">
                  <h4 className="font-medium text-gray-900 mb-2">Expected Result:</h4>
                  <p className="text-sm text-gray-600">{testCase.expectedResult}</p>
                </div>
              )}
              
              {testCase.actualResult && (
                <div className="mb-4">
                  <h4 className="font-medium text-gray-900 mb-2">Actual Result:</h4>
                  <p className="text-sm text-gray-600">{testCase.actualResult}</p>
                </div>
              )}
              
              {testCase.executionTime && (
                <div className="text-xs text-gray-500">
                  Execution Time: {testCase.executionTime}
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default TestCases;
