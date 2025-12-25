/**
 * QA Agent Pro API Service
 * Connects frontend to the revolutionary 4-phase backend system
 */

class QAAgentProAPI {
  constructor(baseURL = 'http://localhost:8000') {
    this.baseURL = baseURL;
    this.wsConnection = null;
    this.listeners = new Map();
  }

  // WebSocket connection for real-time updates
  connectWebSocket() {
    const wsURL = this.baseURL.replace('http', 'ws') + '/ws';
    this.wsConnection = new WebSocket(wsURL);

    this.wsConnection.onopen = () => {
      console.log('🔗 Connected to QA Agent Pro backend');
      this.emit('connection', { status: 'connected' });
    };

    this.wsConnection.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.handleRealtimeUpdate(data);
      } catch (error) {
        console.error('Error parsing WebSocket message:', error);
      }
    };

    this.wsConnection.onclose = () => {
      console.log('🔌 Disconnected from QA Agent Pro backend');
      this.emit('connection', { status: 'disconnected' });
      // Attempt reconnection after 5 seconds
      setTimeout(() => this.connectWebSocket(), 5000);
    };

    this.wsConnection.onerror = (error) => {
      console.error('WebSocket error:', error);
      this.emit('error', { error });
    };
  }

  // Handle real-time updates from backend
  handleRealtimeUpdate(data) {
    const { type, payload } = data;

    switch (type) {
      case 'discovery_update':
        this.emit('discovery', {
          type: 'discovery',
          message: `🔍 AI Discovery: ${payload.description}`,
          severity: 'info',
          timestamp: new Date().toISOString(),
          details: payload
        });
        break;

      case 'generation_update':
        this.emit('generation', {
          type: 'generation',
          message: `⚡ Test Generation: ${payload.testCount} tests created`,
          severity: 'success',
          timestamp: new Date().toISOString(),
          details: payload
        });
        break;

      case 'analysis_update':
        this.emit('analysis', {
          type: 'analysis',
          message: `📊 Analysis Complete: ${payload.insights.length} insights generated`,
          severity: 'info',
          timestamp: new Date().toISOString(),
          details: payload
        });
        break;

      case 'healing_update':
        this.emit('healing', {
          type: 'healing_action',
          message: `🔧 Self-healing: ${payload.action}`,
          severity: 'success',
          timestamp: new Date().toISOString(),
          details: payload
        });
        break;

      case 'health_score_update':
        this.emit('healthScore', {
          score: payload.score,
          trend: payload.trend,
          timestamp: new Date().toISOString()
        });
        break;

      default:
        console.log('Unknown update type:', type);
    }
  }

  // Event listener management
  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event).push(callback);
  }

  off(event, callback) {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event);
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    }
  }

  emit(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(callback => callback(data));
    }
  }

  // API Methods for backend communication

  // Discovery Phase API
  async triggerDiscovery(config = {}) {
    return this.makeRequest('/api/discovery/trigger', {
      method: 'POST',
      body: JSON.stringify(config)
    });
  }

  async getDiscoveryStatus() {
    return this.makeRequest('/api/discovery/status');
  }

  // Generation Phase API
  async generateTests(discoveryResults, config = {}) {
    return this.makeRequest('/api/generation/generate', {
      method: 'POST',
      body: JSON.stringify({ discoveryResults, config })
    });
  }

  async getGeneratedTests(sessionId) {
    return this.makeRequest(`/api/generation/tests/${sessionId}`);
  }

  // Analysis Phase API
  async runAnalysis(testResults) {
    return this.makeRequest('/api/analysis/analyze', {
      method: 'POST',
      body: JSON.stringify({ testResults })
    });
  }

  async getAnalysisResults(analysisId) {
    return this.makeRequest(`/api/analysis/results/${analysisId}`);
  }

  // Healing Phase API
  async triggerHealing(analysisResults, testSuite) {
    return this.makeRequest('/api/healing/heal', {
      method: 'POST',
      body: JSON.stringify({ analysisResults, testSuite })
    });
  }

  async getHealingStatus(healingId) {
    return this.makeRequest(`/api/healing/status/${healingId}`);
  }

  async getHealingHistory(filters = {}) {
    const query = new URLSearchParams(filters).toString();
    return this.makeRequest(`/api/healing/history?${query}`);
  }

  // Orchestration API
  async runCompleteWorkflow(config = {}) {
    return this.makeRequest('/api/orchestrator/run-complete', {
      method: 'POST',
      body: JSON.stringify(config)
    });
  }

  async getWorkflowStatus(workflowId) {
    return this.makeRequest(`/api/orchestrator/status/${workflowId}`);
  }

  // Analytics API
  async getSystemMetrics(timeRange = '7d') {
    return this.makeRequest(`/api/analytics/metrics?range=${timeRange}`);
  }

  async getPerformanceTrends(timeRange = '7d') {
    return this.makeRequest(`/api/analytics/performance?range=${timeRange}`);
  }

  async getHealingAnalytics(timeRange = '7d') {
    return this.makeRequest(`/api/analytics/healing?range=${timeRange}`);
  }

  // Test Management API
  async getTests(filters = {}) {
    const query = new URLSearchParams(filters).toString();
    return this.makeRequest(`/api/tests?${query}`);
  }

  async getTestDetails(testId) {
    return this.makeRequest(`/api/tests/${testId}`);
  }

  async runTest(testId, config = {}) {
    return this.makeRequest(`/api/tests/${testId}/run`, {
      method: 'POST',
      body: JSON.stringify(config)
    });
  }

  async updateTest(testId, updates) {
    return this.makeRequest(`/api/tests/${testId}`, {
      method: 'PUT',
      body: JSON.stringify(updates)
    });
  }

  // Utility method for making HTTP requests
  async makeRequest(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const defaultOptions = {
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
      }
    };

    try {
      const response = await fetch(url, { ...defaultOptions, ...options });
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();
      return { success: true, data };
    } catch (error) {
      console.error(`API request failed for ${endpoint}:`, error);
      return { success: false, error: error.message };
    }
  }

  // Health check
  async checkHealth() {
    return this.makeRequest('/api/health');
  }

  // Get system status
  async getSystemStatus() {
    return this.makeRequest('/api/status');
  }

  // Cleanup
  disconnect() {
    if (this.wsConnection) {
      this.wsConnection.close();
      this.wsConnection = null;
    }
    this.listeners.clear();
  }
}

// Export singleton instance
export const qaAgentAPI = new QAAgentProAPI();
export default qaAgentAPI;

// Usage example:
/*
import qaAgentAPI from './services/qaAgentAPI';

// Connect to real-time updates
qaAgentAPI.connectWebSocket();

// Listen for healing updates
qaAgentAPI.on('healing', (update) => {
  console.log('Healing update:', update);
  // Update UI with healing progress
});

// Trigger complete workflow
const result = await qaAgentAPI.runCompleteWorkflow({
  targetURL: 'https://example.com',
  testTypes: ['functional', 'api', 'visual'],
  healingEnabled: true
});

if (result.success) {
  console.log('Workflow started:', result.data);
} else {
  console.error('Workflow failed:', result.error);
}
*/
