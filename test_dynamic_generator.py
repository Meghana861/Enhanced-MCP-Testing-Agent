import requests
import json
import time

def test_dynamic_generator_workflow():
    """Test the complete Dynamic Generator workflow"""
    
    base_url = "http://localhost:5000"
    
    print("🎯 Testing Dynamic Generator Workflow")
    print("=" * 50)
    
    # Test 1: Start test generation
    print("\n1. Starting Test Generation...")
    test_payload = {
        "url": "https://www.flipkart.com/",
        "testType": "comprehensive",
        "agents": {
            "apiTesting": True,
            "visualRegression": True,
            "selfHealing": True
        },
        "enabledAgents": ["apiTesting", "visualRegression", "selfHealing"]
    }
    
    try:
        response = requests.post(f"{base_url}/api/test/start", 
                               headers={"Content-Type": "application/json"},
                               data=json.dumps(test_payload))
        data = response.json()
        print(f"✅ Test Start: {response.status_code}")
        print(f"   - Status: {data.get('status')}")
        print(f"   - Test ID: {data.get('testId')}")
        print(f"   - URL: {data.get('url')}")
        
        # Wait for generation to complete
        print("\n2. Monitoring Test Generation Progress...")
        max_wait = 15  # seconds
        waited = 0
        
        while waited < max_wait:
            time.sleep(2)
            waited += 2
            
            # Check status
            status_response = requests.get(f"{base_url}/api/test/status")
            if status_response.status_code == 200:
                status_data = status_response.json()
                execution = status_data.get('execution', {})
                
                print(f"   - Progress: {execution.get('progress', 0)}%")
                print(f"   - Phase: {execution.get('currentPhase', 'N/A')}")
                print(f"   - Status: {execution.get('status', 'unknown')}")
                print(f"   - Test Cases Generated: {execution.get('testCasesGenerated', 0)}")
                
                if execution.get('status') == 'completed' and execution.get('progress', 0) >= 100:
                    print(f"✅ Generation Complete!")
                    break
            else:
                print(f"   - Status check failed: {status_response.status_code}")
        
        # Test 2: Check generated test cases
        print("\n3. Checking Generated Test Cases...")
        test_cases_response = requests.get(f"{base_url}/api/test/cases")
        
        if test_cases_response.status_code == 200:
            cases_data = test_cases_response.json()
            test_cases = cases_data.get('testCases', [])
            statistics = cases_data.get('statistics', {})
            test_suite = cases_data.get('testSuite', {})
            
            print(f"✅ Test Cases Retrieved: {len(test_cases)} cases")
            print(f"   - Suite Name: {test_suite.get('name', 'N/A')}")
            print(f"   - Target URL: {test_suite.get('targetUrl', 'N/A')}")
            print(f"   - Statistics: {statistics}")
            
            if test_cases:
                print("\n   Generated Test Cases:")
                for i, case in enumerate(test_cases[:3], 1):  # Show first 3
                    print(f"   {i}. {case.get('name', 'Unknown')} [{case.get('category', 'N/A')}]")
                    print(f"      Priority: {case.get('priority', 'N/A')} | Status: {case.get('status', 'N/A')}")
                    print(f"      Description: {case.get('description', 'No description')[:80]}...")
                
                if len(test_cases) > 3:
                    print(f"   ... and {len(test_cases) - 3} more test cases")
            else:
                print("   ❌ No test cases found!")
        else:
            print(f"   ❌ Failed to retrieve test cases: {test_cases_response.status_code}")
        
        # Test 3: Execute a test case
        if test_cases:
            print("\n4. Testing Individual Test Case Execution...")
            first_test_id = test_cases[0].get('id', 1)
            
            execute_response = requests.post(f"{base_url}/api/test/execute/{first_test_id}")
            if execute_response.status_code == 200:
                exec_data = execute_response.json()
                print(f"✅ Test Case Execution Started")
                print(f"   - Status: {exec_data.get('status')}")
                print(f"   - Message: {exec_data.get('message')}")
                
                # Wait a moment and check updated status
                time.sleep(3)
                updated_cases = requests.get(f"{base_url}/api/test/cases").json()
                updated_test = next((tc for tc in updated_cases.get('testCases', []) if tc.get('id') == first_test_id), None)
                if updated_test:
                    print(f"   - Updated Status: {updated_test.get('status', 'N/A')}")
                    if updated_test.get('execution_time'):
                        print(f"   - Execution Time: {updated_test.get('execution_time')}")
            else:
                print(f"   ❌ Failed to execute test case: {execute_response.status_code}")
        
    except Exception as e:
        print(f"❌ Test Failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Dynamic Generator Test Complete!")
    print("\nNext Steps:")
    print("1. Open frontend at http://localhost:5174")
    print("2. Navigate to 'Dynamic Generator' tab")  
    print("3. Enter a URL and click 'Generating...'")
    print("4. Navigate to 'Test Cases' tab to see generated tests")
    print("5. Execute individual test cases from the Test Cases tab")

if __name__ == "__main__":
    test_dynamic_generator_workflow()
