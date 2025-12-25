import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Play, 
  Settings, 
  ChevronDown, 
  ChevronUp, 
  Globe, 
  Eye, 
  Wrench, 
  Database,
  Zap,
  CheckCircle,
  Clock,
  AlertCircle,
  RefreshCw,
  ExternalLink
} from 'lucide-react';
import APIService from '../api/APIService';

const DynamicGenerator = () => {
  const [url, setUrl] = useState('https://github.com');
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [progress, setProgress] = useState({ discovery: 0, generation: 0 });
  const [currentPhase, setCurrentPhase] = useState('');
  const [testResult, setTestResult] = useState(null);
  const [error, setError] = useState(null);
  const [maxTestCases, setMaxTestCases] = useState(25);
  const [generationMode, setGenerationMode] = useState('enhanced');
  const [realTimeData, setRealTimeData] = useState(null);
  const [pollingStopped, setPollingStopped] = useState(false);
  
  // Backend-driven agent configuration
  const [agents, setAgents] = useState({
    apiTesting: true,
    visualRegression: true,
    selfHealing: true,
    performanceTesting: false,
    securityTesting: false,
    accessibilityTesting: true
  });

  const agentConfig = [
    { 
      key: 'apiTesting', 
      label: 'API Testing', 
      icon: Database, 
      description: 'Test REST APIs, GraphQL endpoints, and data validation',
      color: 'text-blue-600'
    },
    { 
      key: 'visualRegression', 
      label: 'Visual Regression', 
      icon: Eye, 
      description: 'Detect UI changes and visual inconsistencies',
      color: 'text-purple-600'
    },
    { 
      key: 'selfHealing', 
      label: 'Self-Healing', 
      icon: Wrench, 
      description: 'Automatically fix broken locators and test failures',
      color: 'text-green-600'
    },
    { 
      key: 'performanceTesting', 
      label: 'Performance Testing', 
      icon: Zap, 
      description: 'Monitor load times and performance metrics',
      color: 'text-orange-600'
    },
    { 
      key: 'securityTesting', 
      label: 'Security Testing', 
      icon: AlertCircle, 
      description: 'Scan for vulnerabilities and security issues',
      color: 'text-red-600'
    },
    { 
      key: 'accessibilityTesting', 
      label: 'Accessibility Testing', 
      icon: Globe, 
      description: 'Ensure WCAG compliance and accessibility standards',
      color: 'text-indigo-600'
    }
  ];

  const handleAgentToggle = (agentKey) => {
    setAgents(prev => ({
      ...prev,
      [agentKey]: !prev[agentKey]
    }));
  };

  // Real backend-connected test generation
  const startGeneration = async () => {
    if (!url.trim()) return;
    
    setIsRunning(true);
    setCurrentPhase('initializing');
    setProgress({ discovery: 0, generation: 0 });
    setError(null);
    setTestResult(null);
    setRealTimeData(null);
    setPollingStopped(false);

    try {
      // Prepare configuration for backend
      const testConfig = {
        url: url.trim(),
        maxTestCases: maxTestCases,
        depth: 'comprehensive',
        testTypes: Object.keys(agents).filter(key => agents[key]),
        configuration: {
          agents: agents,
          enabledAgentsCount: enabledAgentsCount,
          generationMode: generationMode
        }
      };

      console.log('🚀 Starting real backend test generation:', testConfig);

      // Start the backend test generation
      const startResponse = await APIService.startTestGeneration(testConfig);
      
      if (startResponse.status === 'started') {
        console.log('✅ Backend generation started:', startResponse);
        
        // Start real-time polling for backend status
        const stopPolling = APIService.trackGenerationProgress(
          // Progress callback
          (progressData) => {
            console.log('📊 Real-time progress update:', progressData);
            setRealTimeData(progressData);
            
            const { progress: currentProgress, phase, status } = progressData;
            setCurrentPhase(phase);
            
            // Update progress based on phase
            if (phase?.toLowerCase().includes('analysis') || phase?.toLowerCase().includes('discovery')) {
              setProgress(prev => ({ 
                ...prev, 
                discovery: Math.min(currentProgress || 0, 100) 
              }));
            } else if (phase?.toLowerCase().includes('generat') || phase?.toLowerCase().includes('test')) {
              setProgress(prev => ({ 
                discovery: 100, 
                generation: Math.min(currentProgress || 0, 100) 
              }));
            }
          },
          
          // Completion callback
          (completionData) => {
            console.log('🎉 Generation completed:', completionData);
            setProgress({ discovery: 100, generation: 100 });
            setCurrentPhase('completed');
            setTestResult(completionData);
            setIsRunning(false);
            setPollingStopped(true);
          },
          
          // Error callback
          (error) => {
            console.error('❌ Generation error:', error);
            setError(error.message);
            setCurrentPhase('error');
            setIsRunning(false);
            setPollingStopped(true);
          }
        );
        
        // Store stop function for cleanup
        setStopPollingFn(stopPolling);
        
      } else {
        throw new Error('Failed to start backend test generation');
      }
    } catch (err) {
      console.error('❌ Test generation failed:', err);
      setError(err.message);
      setCurrentPhase('error');
      setIsRunning(false);
    }
  };

  // Store polling cleanup function
  const [stopPollingFn, setStopPollingFn] = useState(null);

  // Cleanup polling on unmount
  useEffect(() => {
    return () => {
      if (stopPollingFn && typeof stopPollingFn === 'function') {
        stopPollingFn();
      }
    };
  }, [stopPollingFn]);

  const getPhaseStatus = (phase) => {
    if (currentPhase === 'completed') return 'completed';
    if (currentPhase === phase) return 'active';
    if (phase === 'discovery' && (currentPhase === 'generation' || currentPhase === 'completed')) return 'completed';
    return 'pending';
  };

  const enabledAgentsCount = Object.values(agents).filter(Boolean).length;

  // Navigate to Test Cases after completion
  const viewGeneratedTests = () => {
    // Navigate to Test Cases tab - this assumes you have routing
    window.location.hash = '#test-cases';
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Enhanced Dynamic Test Generator
          </h1>
          <p className="text-gray-600">
            AI-powered test generation with Playwright + Selenium integration and real-time backend analysis
          </p>
        </div>

        {/* Main Generator Card */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
          
          {/* URL Input Section */}
          <div className="p-6 border-b border-gray-200">
            <label className="block text-sm font-medium text-gray-700 mb-3">
              Target Application URL
            </label>
            <div className="flex gap-3">
              <div className="flex-1">
                <input
                  type="url"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  placeholder="https://example.com"
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500"
                  disabled={isRunning}
                />
              </div>
              <motion.button
                onClick={startGeneration}
                disabled={!url.trim() || isRunning}
                className="px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center gap-2 transition-colors"
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
              >
                <Play className="w-4 h-4" />
                {isRunning ? 'Generating...' : 'Start Enhanced Generation'}
              </motion.button>
            </div>
          </div>

          {/* Configuration Section */}
          <div className="p-6 border-b border-gray-200">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Max Test Cases
                </label>
                <input
                  type="number"
                  value={maxTestCases}
                  onChange={(e) => setMaxTestCases(parseInt(e.target.value) || 25)}
                  min="5"
                  max="50"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  disabled={isRunning}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Generation Mode
                </label>
                <select
                  value={generationMode}
                  onChange={(e) => setGenerationMode(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500"
                  disabled={isRunning}
                >
                  <option value="enhanced">Enhanced (Playwright + Selenium)</option>
                  <option value="basic">Basic (Playwright only)</option>
                </select>
              </div>
            </div>
          </div>

          {/* Advanced Options */}
          <div className="border-b border-gray-200">
            <button
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="w-full px-6 py-4 flex items-center justify-between text-left hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-center gap-3">
                <Settings className="w-5 h-5 text-gray-500" />
                <span className="font-medium text-gray-900">Advanced Testing Options</span>
                <span className="text-sm text-gray-500">
                  ({enabledAgentsCount} agents enabled)
                </span>
              </div>
              {showAdvanced ? (
                <ChevronUp className="w-5 h-5 text-gray-400" />
              ) : (
                <ChevronDown className="w-5 h-5 text-gray-400" />
              )}
            </button>

            <AnimatePresence>
              {showAdvanced && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 'auto', opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.3 }}
                  className="overflow-hidden"
                >
                  <div className="px-6 pb-6">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {agentConfig.map((agent) => {
                        const IconComponent = agent.icon;
                        const isEnabled = agents[agent.key];
                        
                        return (
                          <motion.div
                            key={agent.key}
                            className={`p-4 rounded-lg border-2 cursor-pointer transition-all ${
                              isEnabled
                                ? 'border-blue-300 bg-blue-50'
                                : 'border-gray-200 bg-gray-50 hover:border-gray-300'
                            }`}
                            onClick={() => handleAgentToggle(agent.key)}
                            whileHover={{ scale: 1.02 }}
                            whileTap={{ scale: 0.98 }}
                          >
                            <div className="flex items-start gap-3">
                              <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${
                                isEnabled ? 'bg-blue-500' : 'bg-gray-400'
                              }`}>
                                <IconComponent className="w-4 h-4 text-white" />
                              </div>
                              <div className="flex-1">
                                <h3 className={`font-medium ${agent.color}`}>
                                  {agent.label}
                                </h3>
                                <p className="text-sm text-gray-600 mt-1">
                                  {agent.description}
                                </p>
                              </div>
                            </div>
                          </motion.div>
                        );
                      })}
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Real-time Progress Section */}
          <AnimatePresence>
            {isRunning && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                className="p-6 bg-gray-50"
              >
                <h3 className="font-medium text-gray-900 mb-4">
                  Real-time Generation Progress
                  {generationMode === 'enhanced' && (
                    <span className="ml-2 px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded">
                      Playwright + Selenium
                    </span>
                  )}
                </h3>
                
                {/* Discovery Phase */}
                <div className="mb-6">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
                        getPhaseStatus('discovery') === 'completed' 
                          ? 'bg-green-500 text-white' 
                          : getPhaseStatus('discovery') === 'active'
                          ? 'bg-blue-500 text-white'
                          : 'bg-gray-300 text-gray-600'
                      }`}>
                        {getPhaseStatus('discovery') === 'completed' ? (
                          <CheckCircle className="w-4 h-4" />
                        ) : getPhaseStatus('discovery') === 'active' ? (
                          <RefreshCw className="w-4 h-4 animate-spin" />
                        ) : (
                          <Clock className="w-4 h-4" />
                        )}
                      </div>
                      <span className="font-medium text-gray-900">Website Analysis Phase</span>
                    </div>
                    <span className="text-sm text-gray-600">{progress.discovery}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <motion.div
                      className="bg-blue-500 h-2 rounded-full"
                      initial={{ width: 0 }}
                      animate={{ width: `${progress.discovery}%` }}
                      transition={{ duration: 0.3 }}
                    />
                  </div>
                  <p className="text-sm text-gray-600 mt-1">
                    {generationMode === 'enhanced' 
                      ? 'Deep analysis using Playwright + Selenium for comprehensive discovery'
                      : 'Analyzing target application using Playwright'
                    }
                  </p>
                </div>

                {/* Generation Phase */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
                        getPhaseStatus('generation') === 'completed' 
                          ? 'bg-green-500 text-white' 
                          : getPhaseStatus('generation') === 'active'
                          ? 'bg-blue-500 text-white'
                          : 'bg-gray-300 text-gray-600'
                      }`}>
                        {getPhaseStatus('generation') === 'completed' ? (
                          <CheckCircle className="w-4 h-4" />
                        ) : getPhaseStatus('generation') === 'active' ? (
                          <RefreshCw className="w-4 h-4 animate-spin" />
                        ) : (
                          <Clock className="w-4 h-4" />
                        )}
                      </div>
                      <span className="font-medium text-gray-900">Test Case Generation</span>
                    </div>
                    <span className="text-sm text-gray-600">{progress.generation}%</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <motion.div
                      className="bg-green-500 h-2 rounded-full"
                      initial={{ width: 0 }}
                      animate={{ width: `${progress.generation}%` }}
                      transition={{ duration: 0.3 }}
                    />
                  </div>
                  <p className="text-sm text-gray-600 mt-1">
                    Creating comprehensive test cases from backend analysis results
                  </p>
                </div>

                {/* Real-time Backend Data */}
                {realTimeData && (
                  <div className="mt-4 p-3 bg-white rounded-lg border">
                    <h4 className="text-sm font-medium text-gray-900 mb-2">Backend Status</h4>
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div>Phase: <span className="font-medium">{realTimeData.phase}</span></div>
                      <div>Progress: <span className="font-medium">{realTimeData.progress}%</span></div>
                    </div>
                  </div>
                )}

                {/* Completion Status */}
                {currentPhase === 'completed' && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mt-6 p-4 bg-green-50 border border-green-200 rounded-lg"
                  >
                    <div className="flex items-center gap-2 text-green-800">
                      <CheckCircle className="w-5 h-5" />
                      <span className="font-medium">Generation Complete!</span>
                    </div>
                    <p className="text-green-700 text-sm mt-1">
                      Successfully generated comprehensive test suite using {generationMode} mode
                      {realTimeData?.details?.testCasesGenerated && 
                        ` (${realTimeData.details.testCasesGenerated} test cases)`
                      }
                    </p>
                    
                    <div className="mt-4 flex gap-2">
                      <button
                        onClick={viewGeneratedTests}
                        className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg font-medium transition-colors flex items-center gap-2"
                      >
                        <ExternalLink className="w-4 h-4" />
                        View Generated Test Cases
                      </button>
                      <button
                        onClick={() => window.location.hash = '#live-execution'}
                        className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-lg font-medium transition-colors"
                      >
                        Go to Live Execution
                      </button>
                    </div>
                  </motion.div>
                )}

                {/* Error Status */}
                {currentPhase === 'error' && error && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg"
                  >
                    <div className="flex items-center gap-2 text-red-800">
                      <AlertCircle className="w-5 h-5" />
                      <span className="font-medium">Generation Failed</span>
                    </div>
                    <p className="text-red-700 text-sm mt-1">{error}</p>
                    <button
                      onClick={() => {
                        setError(null);
                        setCurrentPhase('');
                        setIsRunning(false);
                      }}
                      className="mt-3 bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg font-medium transition-colors"
                    >
                      Try Again
                    </button>
                  </motion.div>
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Feature Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-8">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
                <Globe className="w-5 h-5 text-blue-600" />
              </div>
              <h3 className="font-semibold text-gray-900">Enhanced Discovery</h3>
            </div>
            <p className="text-gray-600 text-sm">
              Dual-tool analysis using both Playwright and Selenium for maximum test coverage
            </p>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
                <Wrench className="w-5 h-5 text-green-600" />
              </div>
              <h3 className="font-semibold text-gray-900">Real-time Backend</h3>
            </div>
            <p className="text-gray-600 text-sm">
              Live progress tracking with backend integration and comprehensive logging
            </p>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
            <div className="flex items-center gap-3 mb-3">
              <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
                <Zap className="w-5 h-5 text-purple-600" />
              </div>
              <h3 className="font-semibold text-gray-900">Comprehensive Testing</h3>
            </div>
            <p className="text-gray-600 text-sm">
              Multiple test categories including security, performance, and accessibility
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DynamicGenerator;
