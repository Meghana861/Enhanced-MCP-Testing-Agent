import requests
import json
import time

def test_backend_integration():
    """Test the enhanced backend integration with real-time logging"""
    
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Enhanced Backend Integration")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing Health Check...")
    try:
        response = requests.get(f"{base_url}/api/health")
        print(f"✅ Health Check: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
    
    # Test 2: Test logs endpoint (initial state)
    print("\n2. Testing Initial Logs State...")
    try:
        response = requests.get(f"{base_url}/api/test/logs")
        data = response.json()
        print(f"✅ Initial Logs: {response.status_code}")
        print(f"   - Live logs count: {len(data.get('logs', []))}")
        print(f"   - Execution state: {data.get('execution', {}).get('status', 'idle')}")
        print(f"   - Selenium state: {data.get('selenium', {}).get('isRunning', False)}")
    except Exception as e:
        print(f"❌ Initial Logs Failed: {e}")
    
    # Test 3: Test cases endpoint (initial state)
    print("\n3. Testing Test Cases Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/test/cases")
        data = response.json()
        print(f"✅ Test Cases: {response.status_code}")
        print(f"   - Test cases count: {len(data.get('testCases', []))}")
        print(f"   - Statistics: {data.get('statistics', {})}")
    except Exception as e:
        print(f"❌ Test Cases Failed: {e}")
    
    # Test 4: Debug logs endpoint
    print("\n4. Testing Debug Logs Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/debug/logs?limit=5")
        data = response.json()
        print(f"✅ Debug Logs: {response.status_code}")
        print(f"   - Debug logs count: {len(data.get('logs', []))}")
        print(f"   - Available components: {data.get('components', [])}")
    except Exception as e:
        print(f"❌ Debug Logs Failed: {e}")
    
    # Test 5: Start test execution
    print("\n5. Testing Test Execution Start...")
    try:
        test_payload = {
            "url": "https://httpbin.org/forms/post",
            "testType": "comprehensive"
        }
        response = requests.post(f"{base_url}/api/test/start", 
                               headers={"Content-Type": "application/json"},
                               data=json.dumps(test_payload))
        data = response.json()
        print(f"✅ Test Start: {response.status_code}")
        print(f"   - Status: {data.get('status')}")
        print(f"   - Test ID: {data.get('testId')}")
        print(f"   - Message: {data.get('message')}")
        
        # Wait a moment for execution to start
        time.sleep(3)
        
        # Check logs after execution start
        print("\n6. Testing Logs After Execution Start...")
        response = requests.get(f"{base_url}/api/test/logs")
        data = response.json()
        print(f"✅ Updated Logs: {response.status_code}")
        print(f"   - Live logs count: {len(data.get('logs', []))}")
        print(f"   - Execution state: {data.get('execution', {}).get('status', 'idle')}")
        print(f"   - Current phase: {data.get('execution', {}).get('currentPhase', 'N/A')}")
        print(f"   - Progress: {data.get('execution', {}).get('progress', 0)}%")
        
        # Show recent logs
        recent_logs = data.get('logs', [])[:3]
        if recent_logs:
            print("\n   Recent Logs:")
            for log in recent_logs:
                print(f"   - [{log.get('timestamp')}] {log.get('component')}: {log.get('message')}")
        
    except Exception as e:
        print(f"❌ Test Start Failed: {e}")
    
    # Test 6: Stop test execution
    print("\n7. Testing Test Execution Stop...")
    try:
        response = requests.post(f"{base_url}/api/test/stop")
        data = response.json()
        print(f"✅ Test Stop: {response.status_code}")
        print(f"   - Status: {data.get('status')}")
        print(f"   - Message: {data.get('message')}")
    except Exception as e:
        print(f"❌ Test Stop Failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Backend Integration Test Complete!")
    print("\nNext Steps:")
    print("1. Open frontend at http://localhost:5174")
    print("2. Navigate to 'Live Execution' tab")
    print("3. Click 'Start Execution' to test real backend integration")
    print("4. Navigate to 'Test Cases' tab to see generated test cases")
    print("5. Check real-time logs and execution progress")

if __name__ == "__main__":
    test_backend_integration()
