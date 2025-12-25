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

  // Fetch test cases from backend
  const fetchTestCases = async () => {
    try {
      setLoading(true);
      console.log('Fetching test cases from /api/test/cases...');
      
      const response = await fetch('/api/test/cases');
      console.log('Test cases response status:', response.status);
      
      if (response.ok) {
        const data = await response.json();
        console.log('Test cases data received:', data);
        
        setTestCases(data.testCases || []);
        setStatistics(data.statistics || {});
        setTestSuite(data.testSuite || {});
        
        console.log('Test cases updated:', data.testCases?.length || 0, 'cases');
      } else {
        console.error('Failed to fetch test cases:', response.status, response.statusText);
        
        // Try alternative endpoint for compatibility
        console.log('Trying alternative endpoint /api/test/logs...');
        const logsResponse = await fetch('/api/test/logs');
        if (logsResponse.ok) {
          const logsData = await logsResponse.json();
          console.log('Logs data received:', logsData);
          
          // Extract test cases from logs response if available
          if (logsData.generatedTestSuite?.test_cases) {
            setTestCases(logsData.generatedTestSuite.test_cases);
            setTestSuite(logsData.generatedTestSuite);
            console.log('Test cases extracted from logs:', logsData.generatedTestSuite.test_cases.length);
          }
        }
      }
    } catch (error) {
      console.error('Failed to fetch test cases:', error);
      
      // Mock data for development/testing if backend is unavailable
      const mockTestCases = [
        {
          id: 1,
          name: "Homepage Navigation Test",
          description: "Verify main navigation elements and links are working correctly",
          category: "Functional",
          priority: "High",
          status: "Not Run",
          steps: ["Navigate to homepage", "Verify page loads", "Check navigation links"],
          expectedResult: "All navigation elements should be functional",
          tags: ["navigation", "smoke"]
        },
        {
          id: 2,
          name: "Form Validation Test",
          description: "Test form validation and error handling",
          category: "Functional",
          priority: "High", 
          status: "Not Run",
          steps: ["Locate form", "Submit empty", "Verify validation", "Submit valid data"],
          expectedResult: "Form validation should work correctly",
          tags: ["forms", "validation"]
        }
      ];
      
      console.log('Using mock test cases for development');
      setTestCases(mockTestCases);
      setStatistics({
        total: mockTestCases.length,
        passed: 0,
        failed: 0,
        not_run: mockTestCases.length,
        categories: ["Functional"],
        priorities: ["High", "Medium", "Low"]
      });
      setTestSuite({
        name: "Mock Test Suite",
        description: "Development test cases",
        targetUrl: "https://example.com"
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTestCases();
    
    // Poll for updates every 5 seconds
    const interval = setInterval(fetchTestCases, 5000);
    return () => clearInterval(interval);
  }, []);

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

  const getStatusIcon = (status) => {
    switch (status) {
      case 'Passed':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'Failed':
        return <XCircle className="w-4 h-4 text-red-500" />;
      case 'Running':
        return <PlayCircle className="w-4 h-4 text-blue-500 animate-pulse" />;
      default:
        return <Clock className="w-4 h-4 text-gray-400" />;
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'High':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'Medium':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'Low':
        return 'bg-green-100 text-green-800 border-green-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const toggleGroup = (category) => {
    const newExpanded = new Set(expandedGroups);
    if (newExpanded.has(category)) {
      newExpanded.delete(category);
    } else {
      newExpanded.add(category);
    }
    setExpandedGroups(newExpanded);
  };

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
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search test cases..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Filters */}
        <div className="grid grid-cols-3 gap-2 mb-3">
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="text-xs border border-gray-200 rounded px-2 py-1 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="All">All Categories</option>
            {statistics.categories?.map(category => (
              <option key={category} value={category}>{category}</option>
            ))}
          </select>
          
          <select
            value={selectedPriority}
            onChange={(e) => setSelectedPriority(e.target.value)}
            className="text-xs border border-gray-200 rounded px-2 py-1 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="All">All Priorities</option>
            {statistics.priorities?.map(priority => (
              <option key={priority} value={priority}>{priority}</option>
            ))}
          </select>
          
          <select
            value={selectedStatus}
            onChange={(e) => setSelectedStatus(e.target.value)}
            className="text-xs border border-gray-200 rounded px-2 py-1 focus:outline-none focus:ring-1 focus:ring-blue-500"
          >
            <option value="All">All Status</option>
            <option value="Not Run">Not Run</option>
            <option value="Passed">Passed</option>
            <option value="Failed">Failed</option>
            <option value="Running">Running</option>
          </select>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-4 gap-2 text-center">
          <div className="bg-gray-50 rounded p-2">
            <div className="text-lg font-bold text-gray-900">{statistics.total}</div>
            <div className="text-xs text-gray-600">Total</div>
          </div>
          <div className="bg-green-50 rounded p-2">
            <div className="text-lg font-bold text-green-600">{statistics.passed}</div>
            <div className="text-xs text-green-600">Passed</div>
          </div>
          <div className="bg-red-50 rounded p-2">
            <div className="text-lg font-bold text-red-600">{statistics.failed}</div>
            <div className="text-xs text-red-600">Failed</div>
          </div>
          <div className="bg-blue-50 rounded p-2">
            <div className="text-lg font-bold text-blue-600">{statistics.not_run}</div>
            <div className="text-xs text-blue-600">Not Run</div>
          </div>
        </div>
      </div>

      {/* Test Cases List */}
      <div className="flex-1 overflow-y-auto">
        {Object.keys(groupedTestCases).length === 0 ? (
          <div className="p-4 text-center">
            <FileText className="w-8 h-8 text-gray-400 mx-auto mb-2" />
            <p className="text-gray-500 text-sm">No test cases found</p>
            <p className="text-gray-400 text-xs">Generate tests to see them here</p>
          </div>
        ) : (
          <div className="p-2">
            {Object.entries(groupedTestCases).map(([category, cases]) => (
              <div key={category} className="mb-3">
                <motion.button
                  onClick={() => toggleGroup(category)}
                  className="w-full flex items-center justify-between p-2 bg-gray-50 rounded-lg hover:bg-gray-100"
                >
                  <div className="flex items-center gap-2">
                    {expandedGroups.has(category) ? 
                      <ChevronDown className="w-4 h-4" /> : 
                      <ChevronRight className="w-4 h-4" />
                    }
                    <span className="font-medium text-sm">{category}</span>
                    <span className="text-xs text-gray-500">({cases.length})</span>
                  </div>
                </motion.button>

                <AnimatePresence>
                  {expandedGroups.has(category) && (
                    <motion.div
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: 'auto', opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      className="mt-2 space-y-2"
                    >
                      {cases.map((testCase) => (
                        <motion.div
                          key={testCase.id}
                          className="p-3 border border-gray-200 rounded-lg hover:border-gray-300 transition-colors"
                          whileHover={{ scale: 1.01 }}
                        >
                          <div className="flex items-start justify-between mb-2">
                            <div className="flex-1">
                              <div className="flex items-center gap-2 mb-1">
                                {getStatusIcon(testCase.status)}
                                <h4 className="font-medium text-sm text-gray-900 truncate">
                                  {testCase.name}
                                </h4>
                              </div>
                              <p className="text-xs text-gray-600 mb-2 line-clamp-2">
                                {testCase.description}
                              </p>
                              <div className="flex items-center gap-2 flex-wrap">
                                <span className={`px-2 py-1 rounded text-xs border ${getPriorityColor(testCase.priority)}`}>
                                  {testCase.priority}
                                </span>
                                {testCase.tags?.map((tag, index) => (
                                  <span key={index} className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                                    {tag}
                                  </span>
                                ))}
                              </div>
                            </div>
                            <div className="flex flex-col gap-1 ml-2">
                              {testCase.status === 'Not Run' && (
                                <motion.button
                                  onClick={() => executeTestCase(testCase.id)}
                                  className="p-1 hover:bg-green-100 rounded"
                                  whileHover={{ scale: 1.1 }}
                                  whileTap={{ scale: 0.9 }}
                                  title="Execute Test"
                                >
                                  <PlayCircle className="w-4 h-4 text-green-600" />
                                </motion.button>
                              )}
                              {testCase.screenshot && (
                                <motion.button
                                  className="p-1 hover:bg-blue-100 rounded"
                                  whileHover={{ scale: 1.1 }}
                                  whileTap={{ scale: 0.9 }}
                                  title="View Screenshot"
                                >
                                  <Eye className="w-4 h-4 text-blue-600" />
                                </motion.button>
                              )}
                            </div>
                          </div>
                          
                          {testCase.steps && testCase.steps.length > 0 && (
                            <div className="mt-2 pt-2 border-t border-gray-100">
                              <div className="text-xs text-gray-500 mb-1">Steps: {testCase.steps.length}</div>
                              <div className="text-xs text-gray-600">
                                {testCase.steps.slice(0, 2).map((step, index) => (
                                  <div key={index} className="truncate">• {step}</div>
                                ))}
                                {testCase.steps.length > 2 && (
                                  <div className="text-gray-500">... and {testCase.steps.length - 2} more</div>
                                )}
                              </div>
                            </div>
                          )}
                          
                          {testCase.executionTime && (
                            <div className="mt-2 text-xs text-gray-500">
                              Execution Time: {testCase.executionTime}
                            </div>
                          )}
                        </motion.div>
                      ))}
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

export default TestCases;
