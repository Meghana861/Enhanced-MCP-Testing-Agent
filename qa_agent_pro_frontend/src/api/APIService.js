// Enhanced API Service for QA Agent Pro Frontend
// Handles all backend communication including real-time test generation and monitoring

const API_BASE_URL = 'http://localhost:5000/api';

class APIService {
  static async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      
      // Check if response is JSON
      const contentType = response.headers.get('content-type');
      if (!contentType || !contentType.includes('application/json')) {
        console.warn(`Backend returned non-JSON response for ${endpoint}`);
        // Return appropriate default based on endpoint
        if (endpoint.includes('test-cases') || endpoint.includes('/test/status')) {
          return {
            testCases: [],
            statistics: {
              total: 0,
              passed: 0,
              failed: 0,
              not_run: 0,
              categories: [],
              priorities: []
            },
            testSuite: {
              name: "Backend Not Ready",
              description: "Backend is starting up or endpoint not available",
              targetUrl: ""
            }
          };
        }
        return {};
      }
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
      
      // Return graceful fallbacks for specific endpoints
      if (endpoint.includes('test-cases') || endpoint.includes('/test/status')) {
        return {
          testCases: [],
          statistics: {
            total: 0,
            passed: 0,
            failed: 0,
            not_run: 0,
            categories: [],
            priorities: []
          },
          testSuite: {
            name: "Connection Error",
            description: "Unable to connect to backend server. Please ensure the backend is running on localhost:5000.",
            targetUrl: ""
          }
        };
      }
      
      throw error;
    }
  }

  // Health Check
  static async healthCheck() {
    return this.request('/health');
  }

  // Dashboard APIs
  static async getDashboardSummary() {
    return this.request('/dashboard/summary');
  }

  // Reports APIs - Updated to use the correct backend endpoint
  static async getReportsSummary() {
    try {
      const response = await this.request('/reports/summary');
      return response;
    } catch (error) {
      console.warn('Reports endpoint not available, returning default data');
      return {
        overallHealth: 0,
        totalTests: 0,
        passed: 0,
        failed: 0,
        skipped: 0,
        duration: '0:00',
        criticalIssues: 0,
        priorityBreakdown: [],
        criticalIssuesList: [],
        pieChartData: [
          { name: 'Passed', value: 0, color: '#10B981' },
          { name: 'Failed', value: 0, color: '#EF4444' },
          { name: 'Skipped', value: 0, color: '#F59E0B' }
        ]
      };
    }
  }

  // Test Cases - Updated to use correct backend endpoints
  static async getTestCases(filters = {}) {
    try {
      // First try the new test-cases endpoint
      const response = await this.request('/test-cases');
      
      if (response && response.testCases) {
        // Transform backend data to frontend format
        const testCases = Array.isArray(response.testCases) ? response.testCases.map(tc => ({
          ...tc,
          // Map backend status to frontend status
          status: tc.status === 'Skipped' ? 'Not Run' : tc.status
        })) : [];
        
        return {
          testCases: testCases,
          statistics: response.statistics || {
            total: testCases.length,
            passed: testCases.filter(tc => tc.status === 'Passed').length,
            failed: testCases.filter(tc => tc.status === 'Failed').length,
            not_run: testCases.filter(tc => tc.status === 'Not Run').length,
            categories: [...new Set(testCases.map(tc => tc.category))],
            priorities: [...new Set(testCases.map(tc => tc.priority))]
          },
          testSuite: response.testSuite || {
            name: testCases.length > 0 ? "Generated Test Suite" : "No Test Suite Available",
            description: testCases.length > 0 ? "AI-generated comprehensive test suite" : "Generate test cases using the Dynamic Generator",
            targetUrl: ""
          }
        };
      }
      
      // Fallback to reports endpoint
      return this.getReportsTestCases();
      
    } catch (error) {
      console.error('Error fetching test cases:', error);
      return this.getReportsTestCases(); // fallback
    }
  }

  // Fallback method for test cases
  static async getReportsTestCases() {
    try {
      const response = await this.request('/reports/test-cases');
      
      // Transform backend data to frontend format
      const testCases = Array.isArray(response) ? response.map(tc => ({
        ...tc,
        // Map backend status to frontend status
        status: tc.status === 'Skipped' ? 'Not Run' : tc.status
      })) : [];
      
      // Calculate statistics
      const statistics = {
        total: testCases.length,
        passed: testCases.filter(tc => tc.status === 'Passed').length,
        failed: testCases.filter(tc => tc.status === 'Failed').length,
        not_run: testCases.filter(tc => tc.status === 'Not Run').length,
        categories: [...new Set(testCases.map(tc => tc.category))],
        priorities: [...new Set(testCases.map(tc => tc.priority))]
      };

      return {
        testCases: testCases,
        statistics: statistics,
        testSuite: {
          name: testCases.length > 0 ? "Generated Test Suite" : "No Test Suite Available",
          description: testCases.length > 0 ? "AI-generated comprehensive test suite" : "Generate test cases using the Dynamic Generator",
          targetUrl: ""
        }
      };
    } catch (error) {
      console.error('Error fetching test cases from reports:', error);
      return this.request('/test-cases'); // final fallback
    }
  }

  // Real-time data for LiveExecution - Updated endpoint
  static async getRealTimeData() {
    try {
      const [statusResponse, logsResponse] = await Promise.all([
        this.request('/test/status'),
        this.request('/test/logs')
      ]);
      
      return {
        execution: statusResponse || {},
        logs: logsResponse.logs || [],
        updates: logsResponse.updates || [],
        isExecuting: statusResponse.isRunning || false,
        currentTest: statusResponse.currentTest || null
      };
    } catch (error) {
      console.warn('Real-time data endpoint not available');
      return {
        execution: {},
        logs: [],
        updates: [],
        isExecuting: false,
        currentTest: null
      };
    }
  }

  // Test Generation APIs - Updated to use real backend endpoints
  static async startTestGeneration(testConfig) {
    console.log('🚀 Starting real test generation with config:', testConfig);
    const response = await this.request('/test/start', {
      method: 'POST',
      body: JSON.stringify(testConfig)
    });
    console.log('✅ Test generation started:', response);
    return response;
  }

  static async getTestStatus() {
    return this.request('/test/status');
  }

  static async getTestLogs() {
    return this.request('/test/logs');
  }

  // Live Execution APIs - New endpoints for real-time execution
  static async startLiveExecution(executionConfig) {
    console.log('🔴 Starting live execution:', executionConfig);
    const response = await this.request('/execution/start', {
      method: 'POST',
      body: JSON.stringify(executionConfig)
    });
    console.log('✅ Live execution started:', response);
    return response;
  }

  static async getLiveExecutionStatus() {
    return this.request('/execution/status');
  }

  static async getExecutionReports() {
    return this.request('/execution/reports');
  }

  // Real-time polling utility
  static trackGenerationProgress(progressCallback, completionCallback, errorCallback) {
    let pollingStopped = false;
    
    const pollInterval = setInterval(async () => {
      if (pollingStopped) {
        clearInterval(pollInterval);
        return;
      }
      
      try {
        const status = await this.getTestStatus();
        
        // Call progress callback
        if (progressCallback && typeof progressCallback === 'function') {
          progressCallback(status);
        }
        
        // Check if completed
        if (status.status === 'completed' || status.status === 'failed') {
          clearInterval(pollInterval);
          pollingStopped = true;
          
          if (status.status === 'completed' && completionCallback) {
            completionCallback(status);
          } else if (status.status === 'failed' && errorCallback) {
            errorCallback(new Error(status.error || 'Test execution failed'));
          }
        }
      } catch (error) {
        if (errorCallback && typeof errorCallback === 'function') {
          errorCallback(error);
        }
        clearInterval(pollInterval);
        pollingStopped = true;
      }
    }, 2000); // Poll every 2 seconds
    
    // Return cleanup function
    return () => {
      pollingStopped = true;
      clearInterval(pollInterval);
    };
  }

  // Enhanced Test Generation APIs
  static async startTestGeneration(config) {
    // Use enhanced generation if available
    const payload = {
      url: config.url,
      maxTestCases: config.maxTestCases || 25,
      depth: config.depth || 'comprehensive',
      testTypes: config.testTypes || [],
      configuration: config.configuration || {}
    };
    
    console.log('Starting enhanced test generation with:', payload);
    
    // Use the backend's comprehensive test generation endpoint
    try {
      return await this.request('/test/start', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
    } catch (error) {
      console.error('Test generation failed:', error);
      throw error;
    }
  }

  static async startBasicTest(testConfig) {
    const backendPayload = {
      url: testConfig.url,
      testType: 'comprehensive',
      agents: testConfig.configuration?.agents || {},
      enabledAgents: testConfig.testTypes || []
    };
    
    return this.request('/test/start', {
      method: 'POST',
      body: JSON.stringify(backendPayload),
    });
  }

  // Enhanced Test Generation with Playwright + Selenium
  static async startEnhancedTest(testConfig) {
    const backendPayload = {
      url: testConfig.url,
      maxTestCases: testConfig.maxTestCases || 25,
      depth: testConfig.depth || 'comprehensive'
    };
    
    return this.request('/test/start-enhanced', {
      method: 'POST',
      body: JSON.stringify(backendPayload),
    });
  }

  // Real-time Status and Monitoring
  static async getLiveStatus() {
    // Get comprehensive status including execution state and logs
    return this.request('/test/logs');
  }

  static async getTestStatus() {
    return this.request('/test/logs');
  }

  static async getTestLogs(component = null) {
    const endpoint = component ? `/test/logs?component=${component}` : '/test/logs';
    return this.request(endpoint);
  }

  static async getExecutionLogs() {
    return this.request('/test/logs?component=test_execution');
  }

  static async getGenerationLogs() {
    return this.request('/test/logs?component=test_generation');
  }

  static async getAnalysisLogs() {
    return this.request('/test/logs?component=website_analyzer');
  }

  // Test Execution APIs
  static async executeTestCase(testId) {
    return this.request(`/test/execute/${testId}`, {
      method: 'POST'
    });
  }

  static async executeAllTestCases() {
    return this.request('/test/execute-all', {
      method: 'POST'
    });
  }

  static async stopTest() {
    return this.request('/test/stop', {
      method: 'POST'
    });
  }

  // Real-time Polling Utilities
  static startRealTimePolling(callbacks, options = {}) {
    const {
      statusCallback,
      logsCallback,
      testCasesCallback,
      interval = 2000,
      maxDuration = 300000 // 5 minutes max
    } = options;

    let pollCount = 0;
    const maxPolls = maxDuration / interval;

    const poll = async () => {
      try {
        pollCount++;
        
        // Get status if callback provided
        if (statusCallback) {
          const status = await this.getLiveStatus();
          statusCallback(status);
        }

        // Get logs if callback provided
        if (logsCallback) {
          const logs = await this.getTestLogs();
          logsCallback(logs);
        }

        // Get test cases if callback provided
        if (testCasesCallback) {
          const testCases = await this.getTestCases();
          testCasesCallback(testCases);
        }

        // Continue polling if not exceeded max
        if (pollCount < maxPolls) {
          setTimeout(poll, interval);
        }
        
      } catch (error) {
        console.error('Polling error:', error);
        // Continue polling despite errors
        if (pollCount < maxPolls) {
          setTimeout(poll, interval);
        }
      }
    };

    // Start polling immediately
    poll();

    // Return a function to stop polling
    return () => {
      pollCount = maxPolls; // Stop polling
    };
  }

  // Polling for real-time updates (legacy compatibility)
  static startPolling(callback, interval = 2000) {
    const poll = async () => {
      try {
        const [dashboardData, testStatus] = await Promise.all([
          this.getDashboardSummary(),
          this.getLiveStatus()
        ]);
        
        callback({
          dashboard: dashboardData,
          testStatus: testStatus
        });
      } catch (error) {
        console.error('Polling error:', error);
        callback({
          dashboard: null,
          testStatus: null,
          error: error.message
        });
      }
    };

    poll(); // Initial call
    return setInterval(poll, interval);
  }

  // Generation Progress Tracking
  static async trackGenerationProgress(onProgress, onComplete, onError) {
    let isComplete = false;
    let pollCount = 0;
    const maxPolls = 150; // 5 minutes max (2 second intervals)

    const poll = async () => {
      try {
        pollCount++;
        const status = await this.getLiveStatus();
        
        if (status && status.execution) {
          const { progress, currentPhase, status: execStatus } = status.execution;
          
          // Call progress callback
          if (onProgress) {
            onProgress({
              progress: progress || 0,
              phase: currentPhase || 'initializing',
              status: execStatus || 'running',
              details: status.execution
            });
          }
          
          // Check if complete
          if (execStatus === 'completed' || progress >= 100) {
            isComplete = true;
            if (onComplete) {
              onComplete(status);
            }
            return;
          }
        }
        
        // Continue polling if not complete and within limits
        if (!isComplete && pollCount < maxPolls) {
          setTimeout(poll, 2000);
        } else if (pollCount >= maxPolls && !isComplete) {
          if (onError) {
            onError(new Error('Generation timeout - maximum polling duration exceeded'));
          }
        }
        
      } catch (error) {
        console.error('Generation tracking error:', error);
        if (onError) {
          onError(error);
        }
      }
    };

    // Start tracking
    poll();
    
    // Return stop function
    return () => {
      isComplete = true;
    };
  }

  // Component Status Tracking
  static async getComponentLogs(component) {
    return this.request(`/test/logs?component=${component}`);
  }

  static async getLogsSummary() {
    return this.request('/test/logs/summary');
  }

  // File Downloads
  static async downloadTestFile(fileType) {
    const response = await fetch(`${API_BASE_URL}/download/${fileType}`);
    if (!response.ok) {
      throw new Error(`Download failed: ${response.status}`);
    }
    return response.blob();
  }

  static async downloadPDFReport() {
    const response = await fetch(`${API_BASE_URL}/download/pdf-report`);
    if (!response.ok) {
      throw new Error(`PDF download failed: ${response.status}`);
    }
    return response.blob();
  }
}

export default APIService;
