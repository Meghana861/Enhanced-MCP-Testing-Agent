// Quick frontend-backend connectivity test
// Run this in the browser console to test API connectivity

const testAPI = async () => {
  try {
    console.log('🧪 Testing API connectivity...');
    
    // Test reports summary endpoint
    console.log('📊 Testing reports summary...');
    const response1 = await fetch('http://localhost:5000/api/reports/summary');
    const reportsData = await response1.json();
    console.log('✅ Reports summary:', reportsData);
    
    // Test test cases endpoint
    console.log('📋 Testing test cases...');
    const response2 = await fetch('http://localhost:5000/api/reports/test-cases');
    const testCasesData = await response2.json();
    console.log('✅ Test cases:', testCasesData);
    
    // Test test status endpoint
    console.log('⚡ Testing test status...');
    const response3 = await fetch('http://localhost:5000/api/test/status');
    const statusData = await response3.json();
    console.log('✅ Test status:', statusData);
    
    console.log('🎉 All API endpoints are working correctly!');
    return { reportsData, testCasesData, statusData };
    
  } catch (error) {
    console.error('❌ API test failed:', error);
    return null;
  }
};

// Run the test
testAPI();
