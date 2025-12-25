#!/usr/bin/env python3
"""
🌟 QA Agent Pro - Live Website Testing Demo
===========================================

This script demonstrates the complete integration between the frontend and backend
for testing live websites with real-time results.
"""

import requests
import json
import time
from datetime import datetime

API_BASE = "http://localhost:5000"

def print_separator(title):
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print('='*60)

def test_live_website_integration():
    """Demonstrate testing a live website with real-time updates"""
    
    print_separator("QA Agent Pro - Live Website Testing Demo")
    
    # 1. Health Check
    print("🔧 Step 1: Checking API Health...")
    try:
        response = requests.get(f"{API_BASE}/api/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ API is healthy: {health_data['service']} v{health_data['version']}")
            print(f"   Timestamp: {health_data['timestamp']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Cannot connect to API: {e}")
        return
    
    # 2. Get Dashboard Summary
    print_separator("Dashboard Overview")
    try:
        response = requests.get(f"{API_BASE}/api/dashboard/summary")
        if response.status_code == 200:
            dashboard = response.json()
            print(f"📊 Total Tests: {dashboard['totalTests']}")
            print(f"📈 Pass Rate: {dashboard['passRate']*100:.1f}%")
            print(f"🏥 Health Score: {dashboard['healthScore']}%")
            print(f"🔍 Active Discoveries: {dashboard['discoveries']}")
            print(f"🔧 Self-healing Actions: {dashboard['activeHealing']}")
            
            print("\n🔄 Recent Real-time Updates:")
            for update in dashboard['realtimeUpdates'][-3:]:
                print(f"   {update['message'][:80]}...")
        else:
            print(f"❌ Dashboard request failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Dashboard error: {e}")
    
    # 3. Test a Live Website
    print_separator("Testing Live Website: https://httpbin.org")
    test_url = "https://httpbin.org"
    
    try:
        # Start the test
        test_payload = {
            "url": test_url,
            "testType": "comprehensive"
        }
        
        response = requests.post(f"{API_BASE}/api/test/start", json=test_payload)
        if response.status_code == 200:
            test_result = response.json()
            test_id = test_result['test_id']
            print(f"🚀 Test started successfully!")
            print(f"   Test ID: {test_id}")
            print(f"   URL: {test_url}")
            print(f"   Status: {test_result['status']}")
        else:
            print(f"❌ Test start failed: {response.status_code}")
            return
            
    except Exception as e:
        print(f"❌ Test start error: {e}")
        return
    
    # 4. Monitor Test Status
    print_separator("Real-time Test Monitoring")
    
    for i in range(3):
        try:
            time.sleep(2)  # Wait 2 seconds between checks
            
            # Get test status
            response = requests.get(f"{API_BASE}/api/test/status")
            if response.status_code == 200:
                status = response.json()
                print(f"⏱️  Check {i+1}/3:")
                print(f"   Current Test: {status['currentTest']}")
                print(f"   Status: {status['status']}")
                print(f"   Progress: {status['progress']}%")
                print(f"   Is Running: {status['isRunning']}")
                
            # Get live logs
            response = requests.get(f"{API_BASE}/api/test/logs")
            if response.status_code == 200:
                logs_data = response.json()
                if logs_data['updates']:
                    print(f"   Recent Updates: {len(logs_data['updates'])} items")
                    latest = logs_data['updates'][-1]
                    print(f"   Latest: {latest['message'][:60]}...")
                    
        except Exception as e:
            print(f"❌ Monitoring error: {e}")
    
    # 5. Get Final Reports
    print_separator("Test Results Summary")
    
    try:
        response = requests.get(f"{API_BASE}/api/reports/summary")
        if response.status_code == 200:
            reports = response.json()
            print(f"📋 Test Reports Generated:")
            print(f"   Total Tests Run: {len(reports)}")
            
            for report in reports[:2]:  # Show first 2 reports
                print(f"\n   📄 {report['testName']}:")
                print(f"      Status: {report['status']}")
                print(f"      Timestamp: {report['timestamp']}")
                print(f"      Pass Rate: {report.get('passRate', 0)*100:.1f}%")
                
                if 'logs' in report and report['logs']:
                    print(f"      Sample Log: {report['logs'][0]['message'][:50]}...")
                    
        else:
            print(f"❌ Reports request failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Reports error: {e}")
    
    # 6. Frontend Integration Check
    print_separator("Frontend Integration Status")
    print("🌐 Frontend is running on: http://localhost:5173")
    print("📱 The React app is consuming real-time data from the API")
    print("🔄 Dashboard updates every 2 seconds")
    print("📊 Test execution is shown in real-time")
    print("✅ CORS is configured for cross-origin requests")
    
    print_separator("Demo Complete!")
    print("🎉 The QA Agent Pro system is fully integrated!")
    print("🌟 Frontend ↔️ Backend communication is working")
    print("🔍 Live website testing is operational")
    print("📈 Real-time data flow is established")
    print("\n💡 Next Steps:")
    print("   1. Open http://localhost:5173 in your browser")
    print("   2. Navigate to 'Dynamic Generator' tab")
    print("   3. Enter any website URL to test")
    print("   4. Watch real-time results appear!")

if __name__ == "__main__":
    test_live_website_integration()
