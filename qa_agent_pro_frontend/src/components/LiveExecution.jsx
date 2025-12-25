import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Play, 
  Pause, 
  Square, 
  RefreshCw,
  Eye,
  Database,
  Globe,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  Activity,
  Image,
  Code,
  Terminal
} from 'lucide-react';
import APIService from '../api/APIService';

const LiveExecution = () => {
  const [isExecuting, setIsExecuting] = useState(false);
  const [currentTest, setCurrentTest] = useState(null);
  const [logs, setLogs] = useState([]);
  const [testProgress, setTestProgress] = useState([]);
  const [visualComparison, setVisualComparison] = useState(null);
  const [executionStats, setExecutionStats] = useState({
    totalTests: 0,
    passed: 0,
    failed: 0,
    running: 0
  });
  const [realTimeData, setRealTimeData] = useState({
    execution: {},
    selenium: {},
    logs: []
  });
  const [isConnected, setIsConnected] = useState(false);

  // Real agents from backend
  const agents = [
    { name: 'WebsiteAnalyzer', icon: '🔎', color: 'text-blue-600' },
    { name: 'TestExecutor', icon: '🧪', color: 'text-green-600' },
    { name: 'SeleniumDriver', icon: '🤖', color: 'text-purple-600' },
    { name: 'API', icon: '🌐', color: 'text-indigo-600' },
    { name: 'TestGeneration', icon: '⚡', color: 'text-orange-600' }
  ];

  // Fetch real-time logs and execution data from backend
  const fetchRealTimeData = useCallback(async () => {
    try {
      console.log('🔄 Fetching real-time execution data...');
      
      // Get live execution status from new endpoint
      const executionData = await APIService.getLiveExecutionStatus();
      console.log('📊 Live execution data received:', executionData);
      
      if (executionData) {
        setIsConnected(true);
        
        // Update execution status
        setIsExecuting(executionData.isRunning || false);
        setCurrentTest(executionData.currentTest || null);
        
        // Update execution stats
        setExecutionStats({
          totalTests: executionData.statistics?.totalTests || 0,
          passed: executionData.statistics?.passed || 0,
          failed: executionData.statistics?.failed || 0,
          running: executionData.statistics?.running || 0
        });
        
        // Update test progress from current test steps
        if (executionData.currentTestSteps && Array.isArray(executionData.currentTestSteps)) {
          setTestProgress(executionData.currentTestSteps);
        }
        
        // Update logs from execution logs
        if (executionData.executionLogs && Array.isArray(executionData.executionLogs)) {
          const formattedLogs = executionData.executionLogs.map((log, index) => ({
            id: log.id || Date.now() + index,
            timestamp: new Date(log.timestamp).toLocaleTimeString(),
            agent: log.component || 'System',
            icon: getAgentIcon(log.component),
            message: log.message || log.details || 'No message',
            type: log.level?.toLowerCase() || 'info'
          }));
          setLogs(formattedLogs);
        }
        
        // Also get general real-time data for additional context
        const generalData = await APIService.getRealTimeData();
        if (generalData) {
          setRealTimeData(generalData);
          
          // Merge additional logs if available
          if (generalData.logs && Array.isArray(generalData.logs)) {
            const additionalLogs = generalData.logs.map((log, index) => ({
              id: log.id || Date.now() + index + 1000,
              timestamp: new Date(log.timestamp).toLocaleTimeString(),
              agent: log.component || 'System',
              icon: getAgentIcon(log.component),
              message: log.message || log.details || 'No message',
              type: log.level?.toLowerCase() || 'info'
            }));
            
            // Combine and deduplicate logs
            setLogs(prevLogs => {
              const allLogs = [...prevLogs, ...additionalLogs];
              const uniqueLogs = allLogs.filter((log, index, self) => 
                index === self.findIndex(l => l.message === log.message && l.timestamp === log.timestamp)
              );
              return uniqueLogs.slice(-25); // Keep last 25 logs
            });
          }
        }
      } else {
        setIsConnected(false);
        console.warn('⚠️ No execution data available');
      }
    } catch (error) {
      console.error('❌ Failed to fetch real-time execution data:', error);
      setIsConnected(false);
      // Set fallback data
      setRealTimeData({
        execution: {},
        logs: [],
        isExecuting: false,
        currentTest: null
      });
    }
  }, []);

  // Get agent icon based on component name
  const getAgentIcon = (component) => {
    const agentMap = {
      'WebsiteAnalyzer': '🔎',
      'TestExecutor': '🧪',
      'SeleniumDriver': '🤖',
      'API': '🌐',
      'TestGeneration': '⚡',
      'System': '⚙️'
    };
    return agentMap[component] || '📝';
  };

  // Poll for real-time updates
  useEffect(() => {
    fetchRealTimeData(); // Initial fetch
    
    // Less aggressive polling - every 10 seconds instead of 2
    // This significantly reduces server requests and prevents blinking
    const interval = setInterval(fetchRealTimeData, 10000);
    
    return () => clearInterval(interval);
  }, [fetchRealTimeData]);

  // Start live test execution
  const startExecution = async () => {
    try {
      console.log('🚀 Starting live test execution...');
      
      // First, fetch available test cases to execute
      const testCasesData = await APIService.getTestCases();
      const availableTestCases = testCasesData?.testCases || [];
      
      if (availableTestCases.length === 0) {
        alert('No test cases available for execution. Please generate test cases first using the Dynamic Generator.');
        return;
      }
      
      console.log(`📋 Found ${availableTestCases.length} test cases to execute`);
      
      // Use the live execution API endpoint
      const response = await APIService.startLiveExecution({
        testCaseIds: [], // Empty means execute all available test cases
        mode: 'sequential'
      });
      
      if (response.status === 'started') {
        console.log('✅ Live execution started:', response);
        setIsExecuting(true);
        setCurrentTest('Live Execution Started');
        
        // Start more frequent polling during execution
        const executionInterval = setInterval(fetchRealTimeData, 2000);
        
        // Stop frequent polling when execution completes
        const checkCompletion = setInterval(() => {
          if (!isExecuting) {
            clearInterval(executionInterval);
            clearInterval(checkCompletion);
          }
        }, 1000);
      } else {
        console.error('❌ Failed to start execution:', response);
        alert('Failed to start test execution. Please ensure test cases are available.');
      }
    } catch (error) {
      console.error('❌ Error starting execution:', error);
      alert('Error starting test execution. Please check the backend connection.');
    }
  };

  // Stop test execution
  const stopExecution = async () => {
    try {
      setIsExecuting(false);
      setCurrentTest(null);
      console.log('⏹️ Test execution stopped');
    } catch (error) {
      console.error('❌ Error stopping execution:', error);
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'running':
        return <RefreshCw className="w-4 h-4 text-blue-500 animate-spin" />;
      case 'failed':
        return <XCircle className="w-4 h-4 text-red-500" />;
      default:
        return <Clock className="w-4 h-4 text-gray-400" />;
    }
  };

  const getLogTypeColor = (type) => {
    switch (type) {
      case 'error':
        return 'text-red-600 bg-red-50 border-red-200';
      case 'warning':
        return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      default:
        return 'text-gray-700 bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2">
                Live Execution Monitor
              </h1>
              <div className="flex items-center gap-4">
                <p className="text-gray-600">
                  Real-time test execution with live logs, progress tracking, and visual comparisons
                </p>
                <div className="flex items-center gap-2">
                  <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></div>
                  <span className={`text-xs font-medium ${isConnected ? 'text-green-600' : 'text-red-600'}`}>
                    {isConnected ? 'Connected' : 'Disconnected'}
                  </span>
                </div>
              </div>
              {currentTest && (
                <div className="mt-2 px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium inline-block">
                  {typeof currentTest === 'object' 
                    ? JSON.stringify(currentTest) 
                    : String(currentTest)
                  }
                </div>
              )}
              {realTimeData.execution?.currentPhase && (
                <div className="mt-1 text-sm text-gray-600">
                  Current Phase: {realTimeData.execution.currentPhase}
                </div>
              )}
            </div>
            
            {/* Control Buttons */}
            <div className="flex items-center gap-3">
              {!isExecuting ? (
                <motion.button
                  onClick={startExecution}
                  className="px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 flex items-center gap-2 transition-colors"
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <Play className="w-4 h-4" />
                  Start Execution
                </motion.button>
              ) : (
                <div className="flex gap-2">
                  <motion.button
                    className="px-4 py-3 bg-yellow-600 text-white rounded-lg font-medium hover:bg-yellow-700 flex items-center gap-2 transition-colors"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <Pause className="w-4 h-4" />
                    Pause
                  </motion.button>
                  <motion.button
                    onClick={stopExecution}
                    className="px-4 py-3 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700 flex items-center gap-2 transition-colors"
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <Square className="w-4 h-4" />
                    Stop
                  </motion.button>
                </div>
              )}
            </div>
          </div>

          {/* Execution Stats */}
          {(isExecuting || realTimeData.execution?.status) && (
            <div className="mt-4 grid grid-cols-5 gap-4">
              <div className="bg-white p-4 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-600">Total Tests</span>
                  <span className="text-lg font-bold text-gray-900">{executionStats.totalTests}</span>
                </div>
              </div>
              <div className="bg-white p-4 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-600">Passed</span>
                  <span className="text-lg font-bold text-green-600">{executionStats.passed}</span>
                </div>
              </div>
              <div className="bg-white p-4 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-600">Failed</span>
                  <span className="text-lg font-bold text-red-600">{executionStats.failed}</span>
                </div>
              </div>
              <div className="bg-white p-4 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-600">Running</span>
                  <span className="text-lg font-bold text-blue-600">{executionStats.running}</span>
                </div>
              </div>
              <div className="bg-white p-4 rounded-lg border border-gray-200">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-600">Progress</span>
                  <span className="text-lg font-bold text-purple-600">
                    {realTimeData.execution?.progress || 0}%
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Three Column Layout */}
        <div className="grid grid-cols-12 gap-6 h-[calc(100vh-300px)]">
          
          {/* Left Column - Live Log */}
          <div className="col-span-4">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 h-full flex flex-col">
              <div className="p-4 border-b border-gray-200">
                <div className="flex items-center gap-2">
                  <Terminal className="w-5 h-5 text-gray-600" />
                  <h3 className="font-semibold text-gray-900">Live Agent Logs</h3>
                  <div className="ml-auto flex items-center gap-1">
                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                    <span className="text-xs text-green-600">Live</span>
                  </div>
                </div>
              </div>
              
              <div className="flex-1 p-4 overflow-y-auto">
                <div className="space-y-2">
                  {logs.length === 0 && !isExecuting && (
                    <div className="text-center py-8">
                      <Activity className="w-8 h-8 text-gray-400 mx-auto mb-2" />
                      <p className="text-gray-500 mb-4">No logs yet. Start execution to see live agent activity.</p>
                      <p className="text-sm text-gray-400">
                        💡 Tip: Generate test cases first in the Test Cases tab, then return here to execute them live!
                      </p>
                    </div>
                  )}
                  
                  {logs.map((log) => (
                    <motion.div
                      key={log.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      className={`p-3 rounded-lg border ${getLogTypeColor(log.type)}`}
                    >
                      <div className="flex items-start gap-2">
                        <span className="text-lg">{log.icon}</span>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 mb-1">
                            <span className="text-xs font-medium text-gray-900">
                              {typeof log.agent === 'object' 
                                ? JSON.stringify(log.agent) 
                                : String(log.agent || 'System')
                              }
                            </span>
                            <span className="text-xs text-gray-500">{log.timestamp}</span>
                          </div>
                          <p className="text-sm text-gray-700">
                            {typeof log.message === 'object' 
                              ? JSON.stringify(log.message) 
                              : String(log.message || 'No message')
                            }
                          </p>
                        </div>
                      </div>
                    </motion.div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Center Column - Test Progress */}
          <div className="col-span-4">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 h-full flex flex-col">
              <div className="p-4 border-b border-gray-200">
                <div className="flex items-center gap-2">
                  <Activity className="w-5 h-5 text-gray-600" />
                  <h3 className="font-semibold text-gray-900">Test Progress</h3>
                  {currentTest && (
                    <span className="ml-auto text-sm text-blue-600 font-medium">{currentTest}</span>
                  )}
                </div>
              </div>
              
              <div className="flex-1 p-4">
                {!currentTest && (
                  <div className="text-center py-8">
                    <Clock className="w-8 h-8 text-gray-400 mx-auto mb-2" />
                    <p className="text-gray-500">No test running. Start execution to see progress.</p>
                  </div>
                )}

                {currentTest && (
                  <div className="space-y-3">
                    <div className="mb-4">
                      <h4 className="font-medium text-gray-900 mb-2">
                        {typeof currentTest === 'object' 
                          ? JSON.stringify(currentTest) 
                          : String(currentTest)
                        }
                      </h4>
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-blue-500 h-2 rounded-full transition-all duration-300" 
                          style={{ width: `${realTimeData.execution?.progress || 0}%` }}
                        ></div>
                      </div>
                      <div className="flex justify-between items-center mt-1">
                        <p className="text-xs text-gray-600">
                          Step {executionStats.running > 0 ? 
                            testProgress.filter(step => step.status === 'completed').length + 1 : 
                            testProgress.filter(step => step.status === 'completed').length
                          } of {testProgress.length} 
                          {testProgress.length > 0 ? ' completed' : ''}
                        </p>
                        <p className="text-xs text-gray-600">
                          Test {executionStats.totalTests > 0 ? 
                            `${Math.min(executionStats.passed + executionStats.failed + executionStats.running, executionStats.totalTests)} of ${executionStats.totalTests}` : 
                            '0 of 0'
                          }
                        </p>
                      </div>
                    </div>

                    {testProgress.map((step) => (
                      <motion.div
                        key={step.id}
                        className={`p-3 rounded-lg border transition-all ${
                          step.status === 'failed' 
                            ? 'bg-red-50 border-red-200' 
                            : step.status === 'running'
                            ? 'bg-blue-50 border-blue-200'
                            : step.status === 'completed'
                            ? 'bg-green-50 border-green-200'
                            : 'bg-gray-50 border-gray-200'
                        }`}
                        initial={{ opacity: 0.7 }}
                        animate={{ opacity: 1 }}
                      >
                        <div className="flex items-center gap-3">
                          {getStatusIcon(step.status)}
                          <div className="flex-1">
                            <p className="text-sm font-medium text-gray-900">
                              {typeof step.name === 'object' 
                                ? JSON.stringify(step.name) 
                                : String(step.name || 'Test Step')
                              }
                            </p>
                            {step.duration && (
                              <p className="text-xs text-gray-600">{step.duration}</p>
                            )}
                          </div>
                          <span className="text-xs text-gray-500">#{step.id}</span>
                        </div>
                      </motion.div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Right Column - Visuals & Data */}
          <div className="col-span-4">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 h-full flex flex-col">
              <div className="p-4 border-b border-gray-200">
                <div className="flex items-center gap-2">
                  <Eye className="w-5 h-5 text-gray-600" />
                  <h3 className="font-semibold text-gray-900">Visual Comparison</h3>
                  {visualComparison && (
                    <span className="ml-auto text-xs text-purple-600 font-medium">
                      {visualComparison.differences} differences found
                    </span>
                  )}
                </div>
              </div>
              
              <div className="flex-1 p-4">
                {!visualComparison && (
                  <div className="text-center py-8">
                    <Image className="w-8 h-8 text-gray-400 mx-auto mb-2" />
                    <p className="text-gray-500">No visual data available. Run visual regression tests to see comparisons.</p>
                  </div>
                )}

                {visualComparison && (
                  <div className="space-y-4">
                    {/* Comparison Images */}
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <p className="text-xs font-medium text-gray-700 mb-2">Golden Image</p>
                        <div className="aspect-video bg-gradient-to-br from-blue-100 to-blue-200 rounded-lg border border-gray-200 flex items-center justify-center">
                          <span className="text-xs text-gray-600">Golden Screenshot</span>
                        </div>
                      </div>
                      <div>
                        <p className="text-xs font-medium text-gray-700 mb-2">Current Image</p>
                        <div className="aspect-video bg-gradient-to-br from-orange-100 to-orange-200 rounded-lg border border-gray-200 flex items-center justify-center">
                          <span className="text-xs text-gray-600">Current Screenshot</span>
                        </div>
                      </div>
                    </div>

                    {/* Difference Highlight */}
                    <div>
                      <p className="text-xs font-medium text-gray-700 mb-2">Differences Highlighted</p>
                      <div className="aspect-video bg-gradient-to-br from-pink-100 to-pink-200 rounded-lg border border-pink-300 flex items-center justify-center relative">
                        <span className="text-xs text-gray-600">Diff Visualization</span>
                        {/* Mock failed element highlight */}
                        <div className="absolute top-4 left-4 w-16 h-8 border-2 border-red-500 bg-red-100 bg-opacity-50 rounded"></div>
                        <div className="absolute bottom-4 right-4 w-12 h-6 border-2 border-red-500 bg-red-100 bg-opacity-50 rounded"></div>
                      </div>
                    </div>

                    {/* Analysis Data */}
                    <div className="space-y-2">
                      <div className="flex justify-between items-center">
                        <span className="text-xs text-gray-600">Differences:</span>
                        <span className="text-xs font-medium text-red-600">{visualComparison.differences} pixels</span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-xs text-gray-600">Threshold:</span>
                        <span className="text-xs font-medium text-gray-900">{visualComparison.threshold}%</span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-xs text-gray-600">Status:</span>
                        <span className="text-xs font-medium text-red-600">Failed</span>
                      </div>
                    </div>

                    {/* Failed Element Info */}
                    <div className="bg-red-50 border border-red-200 rounded-lg p-3">
                      <div className="flex items-center gap-2 mb-2">
                        <XCircle className="w-4 h-4 text-red-500" />
                        <span className="text-sm font-medium text-red-800">Element Failure Detected</span>
                      </div>
                      <p className="text-xs text-red-700">
                        Submit button position changed by 15px. Auto-healing in progress...
                      </p>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LiveExecution;
