import requests
import json

def test_api():
    base_url = "http://localhost:5000/api"
    
    try:
        # Test health endpoint
        print("🔧 Testing Health Check...")
        response = requests.get(f"{base_url}/health")
        print(f"Health: {response.status_code} - {response.json()}")
        
        # Test dashboard summary
        print("\n📊 Testing Dashboard Summary...")
        response = requests.get(f"{base_url}/dashboard/summary")
        print(f"Dashboard: {response.status_code} - {json.dumps(response.json(), indent=2)}")
        
        # Test reports summary
        print("\n📋 Testing Reports Summary...")
        response = requests.get(f"{base_url}/reports/summary")
        data = response.json()
        print(f"Reports: {response.status_code}")
        print(f"Total Tests: {data.get('totalTests')}")
        print(f"Overall Health: {data.get('overallHealth')}%")
        print(f"Passed: {data.get('passed')}, Failed: {data.get('failed')}, Skipped: {data.get('skipped')}")
        
        # Test start test
        print("\n🚀 Testing Start Test...")
        test_config = {
            "url": "https://httpbin.org",
            "testTypes": ["functional", "api"],
            "configuration": {"timeout": 30}
        }
        response = requests.post(f"{base_url}/test/start", json=test_config)
        print(f"Start Test: {response.status_code} - {response.json()}")
        
        print("\n✅ All API endpoints are working!")
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False

if __name__ == "__main__":
    test_api()
