// API Service for QA Agent Pro Frontend
// Handles all backend communication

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
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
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

  // Reports APIs
  static async getReportsSummary() {
    return this.request('/reports/summary');
  }

  static async getTestCases(filters = {}) {
    const queryParams = new URLSearchParams(filters).toString();
    const endpoint = queryParams ? `/reports/test-cases?${queryParams}` : '/reports/test-cases';
    return this.request(endpoint);
  }

  // Test Execution APIs
  static async startTest(testConfig) {
    // Transform testConfig to match backend expectations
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

  static async getTestStatus() {
    // Use the actual logs endpoint that provides execution state
    return this.request('/test/logs');
  }

  static async getTestCases() {
    // Get test cases from the new endpoint
    return this.request('/test/cases');
  }

  static async getTestLogs() {
    return this.request('/test/logs');
  }

  static async stopTest() {
    return this.request('/test/stop', {
      method: 'POST'
    });
  }

  static async executeTestCase(testId) {
    return this.request(`/test/execute/${testId}`, {
      method: 'POST'
    });
  }

  // Polling for real-time updates
  static startPolling(callback, interval = 2000) {
    const poll = async () => {
      try {
        const [dashboardData, testStatus] = await Promise.all([
          this.getDashboardSummary(),
          this.getTestStatus()
        ]);
        
        callback({
          dashboard: dashboardData,
          testStatus: testStatus
        });
      } catch (error) {
        console.error('Polling error:', error);
        callback({ error: error.message });
      }
    };

    // Initial call
    poll();
    
    // Set up interval
    const intervalId = setInterval(poll, interval);
    
    // Return cleanup function
    return () => clearInterval(intervalId);
  }

  // WebSocket-like polling for live execution
  static startLivePolling(callback, interval = 1000) {
    const poll = async () => {
      try {
        const data = await this.getTestLogs();
        callback(data);
      } catch (error) {
        console.error('Live polling error:', error);
        callback({ error: error.message });
      }
    };

    const intervalId = setInterval(poll, interval);
    return () => clearInterval(intervalId);
  }

  // Execute generated test cases using Selenium
  async executeSeleniumTests(url) {
    try {
      const response = await fetch(`${this.baseURL}/api/test/execute-selenium`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ url })
      });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error executing Selenium tests:', error);
      throw error;
    }
  }

  // Get Selenium execution status
  async getSeleniumStatus() {
    try {
      const response = await fetch(`${this.baseURL}/api/test/selenium-status`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      return await response.json();
    } catch (error) {
      console.error('Error getting Selenium status:', error);
      throw error;
    }
  }

  // Download test files
  async downloadTestFile(fileType) {
    try {
      const response = await fetch(`${this.baseURL}/api/test/download/${fileType}`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      // Create download link
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `test_scripts.${fileType === 'python' ? 'py' : fileType}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      return { success: true };
    } catch (error) {
      console.error('Error downloading test file:', error);
      throw error;
    }
  }

  // Download PDF report
  async downloadPDFReport() {
    try {
      const response = await fetch(`${this.baseURL}/api/test/download-pdf-report`);
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      
      // Create download link
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'test_execution_report.pdf';
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      return { success: true };
    } catch (error) {
      console.error('Error downloading PDF report:', error);
      throw error;
    }
  }
}

export default APIService;
