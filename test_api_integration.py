#!/usr/bin/env python3
"""
Test script to verify API integration and live logging functionality
"""

import requests
import json
import time

# API base URL
API_BASE = "http://localhost:5000/api"

def test_api_health():
    """Test API health endpoint"""
    try:
        response = requests.get(f"{API_BASE}/health")
        print(f"✅ Health Check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health Check Failed: {e}")
        return False

def test_website_analysis():
    """Test website analysis with live logging"""
    try:
        # Start analysis
        payload = {
            "url": "https://httpbin.org",
            "maxTestCases": 20,
            "testTypes": ["functional", "ui", "api"]
        }
        
        print(f"🚀 Starting analysis for: {payload['url']}")
        response = requests.post(f"{API_BASE}/test/start", 
                               json=payload,
                               headers={"Content-Type": "application/json"})
        
        print(f"   Start Response: {response.status_code}")
        print(f"   Response: {response.json()}")
        
        if response.status_code != 200:
            return False
            
        # Monitor progress and logs
        for i in range(10):  # Monitor for 20 seconds
            time.sleep(2)
            
            # Get status
            status_response = requests.get(f"{API_BASE}/test/status")
            if status_response.status_code == 200:
                status = status_response.json()
                print(f"📊 Progress: {status.get('progress', 0)}% - {status.get('phase', 'Unknown')}")
                
                # Get logs
                logs_response = requests.get(f"{API_BASE}/test/logs")
                if logs_response.status_code == 200:
                    logs_data = logs_response.json()
                    logs = logs_data.get("logs", [])
                    
                    # Show latest logs
                    if logs:
                        latest_log = logs[-1]
                        print(f"   📝 Latest: {latest_log.get('message', 'No message')}")
                
                # Check if completed
                if not status.get('isRunning', True):
                    print("✅ Analysis completed!")
                    break
            
        return True
        
    except Exception as e:
        print(f"❌ Analysis Test Failed: {e}")
        return False

def test_get_test_cases():
    """Test retrieving generated test cases"""
    try:
        response = requests.get(f"{API_BASE}/test-cases")
        print(f"📋 Test Cases: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            test_cases = data.get("testCases", [])
            print(f"   Found {len(test_cases)} test cases")
            
            if test_cases:
                for i, tc in enumerate(test_cases[:3]):  # Show first 3
                    print(f"   {i+1}. {tc.get('name', 'Unknown')} - {tc.get('status', 'Unknown')}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Test Cases Failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing QA Agent Pro API Integration")
    print("=" * 50)
    
    # Run tests
    tests = [
        ("Health Check", test_api_health),
        ("Website Analysis", test_website_analysis),
        ("Get Test Cases", test_get_test_cases)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        print("-" * 30)
        result = test_func()
        results.append((test_name, result))
        print()
    
    # Summary
    print("📊 Test Results Summary")
    print("=" * 50)
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nOverall: {passed}/{total} tests passed")
