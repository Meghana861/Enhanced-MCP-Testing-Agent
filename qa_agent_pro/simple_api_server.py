"""
QA Agent Pro - Simplified Flask API Backend
Serves the frontend with mock data that simulates real testing data
"""

import json
import threading
import time
import random
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import logging

# Import our real services and agents
try:
    from qa_agent_pro.services.real_test_generator import real_test_generator
    from qa_agent_pro.services.comprehensive_website_analyzer import comprehensive_analyzer
    from qa_agent_pro.services.enhanced_test_generator import enhanced_test_generator
    from qa_agent_pro.agents.selenium_test_executor import selenium_executor
    from qa_agent_pro.services.pdf_report_generator import pdf_generator
    from services.enhanced_debug_logger import EnhancedDebugLogger
    debug_logger = EnhancedDebugLogger()
    REAL_SERVICES_AVAILABLE = True
    debug_logger.log_info("STARTUP", "All real services including enhanced test generator loaded successfully")
except ImportError as e:
    print(f"Real services not available: {e}")
    REAL_SERVICES_AVAILABLE = False
    
    # Still try to initialize the enhanced debug logger for mock mode
    try:
        from services.enhanced_debug_logger import EnhancedDebugLogger
        debug_logger = EnhancedDebugLogger()
        debug_logger.log_info("STARTUP", "Enhanced debug logger initialized in mock mode")
    except ImportError:
        # Create a mock debug logger as fallback
        class MockDebugLogger:
            def log_info(self, *args, **kwargs): pass
            def log_error(self, *args, **kwargs): pass
            def log_debug(self, *args, **kwargs): pass
            def log_warning(self, *args, **kwargs): pass
            def log_execution_start(self, *args, **kwargs): pass
            def log_execution_complete(self, *args, **kwargs): pass
            def log_step(self, *args, **kwargs): pass
            def log_website_analysis(self, *args, **kwargs): pass
            def log_test_generation(self, *args, **kwargs): pass
            def log_selenium_execution(self, *args, **kwargs): pass
            def log_api_request(self, *args, **kwargs): pass
            def log_api_response(self, *args, **kwargs): pass
            def get_live_logs(self, *args, **kwargs): return []
            def get_logs(self, *args, **kwargs): return []
            def get_components(self, *args, **kwargs): return []
            def get_summary(self, *args, **kwargs): return {}
        debug_logger = MockDebugLogger()

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend connection

# Global test execution state
test_execution_state = {
    "is_running": False,
    "current_test": None,
    "live_logs": [],
    "real_time_updates": [],
    "test_results": [],
    "health_score": 87,
    "selenium_execution_state": {
        "is_running": False,
        "current_test_index": 0,
        "total_tests": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "generated_files": {},
        "pdf_report_path": None,
        "current_test_name": None,
        "test_steps": [],
        "execution_logs": []
    },
    "generated_test_cases": [],
    "website_analysis_complete": False,
    "test_generation_complete": False
}

# Simulate some test results
mock_test_results = [
    {
        "id": 1,
        "name": "User Authentication Flow",
        "category": "Security",
        "priority": "High",
        "status": "Passed",
        "duration": "2:45",
        "timestamp": (datetime.now() - timedelta(hours=1)).isoformat(),
        "rootCause": None,
        "suggestedFix": None,
        "screenshot": None,
        "stackTrace": None,
        "logs": [
            {"timestamp": "14:28:10", "level": "INFO", "message": "Starting authentication test"},
            {"timestamp": "14:28:12", "level": "DEBUG", "message": "Entering credentials"},
            {"timestamp": "14:28:15", "level": "SUCCESS", "message": "Authentication successful"}
        ]
    },
    {
        "id": 2,
        "name": "Payment Gateway Integration",
        "category": "E-commerce",
        "priority": "High",
        "status": "Failed",
        "duration": "1:30",
        "timestamp": (datetime.now() - timedelta(minutes=30)).isoformat(),
        "rootCause": "Payment gateway returned 502 error during checkout process",
        "suggestedFix": "Implement retry mechanism with exponential backoff for payment gateway calls",
        "screenshot": "/api/screenshots/payment-failure.png",
        "stackTrace": "PaymentError: Gateway timeout at checkout.js:142",
        "logs": [
            {"timestamp": "15:10:05", "level": "INFO", "message": "Starting payment test"},
            {"timestamp": "15:10:08", "level": "DEBUG", "message": "Processing payment request"},
            {"timestamp": "15:10:12", "level": "ERROR", "message": "Payment gateway timeout"},
            {"timestamp": "15:10:13", "level": "FAIL", "message": "Payment test failed"}
        ]
    },
    {
        "id": 3,
        "name": "Product Search Functionality",
        "category": "Core Features",
        "priority": "Medium",
        "status": "Passed",
        "duration": "3:20",
        "timestamp": (datetime.now() - timedelta(minutes=45)).isoformat(),
        "rootCause": None,
        "suggestedFix": None,
        "screenshot": None,
        "stackTrace": None,
        "logs": [
            {"timestamp": "14:45:20", "level": "INFO", "message": "Starting search test"},
            {"timestamp": "14:45:25", "level": "DEBUG", "message": "Executing search query"},
            {"timestamp": "14:45:30", "level": "SUCCESS", "message": "Search completed successfully"}
        ]
    },
    {
        "id": 4,
        "name": "Database Connection Pool",
        "category": "Infrastructure",
        "priority": "Medium",
        "status": "Skipped",
        "duration": "0:00",
        "timestamp": (datetime.now() - timedelta(minutes=15)).isoformat(),
        "rootCause": "Database maintenance window active",
        "suggestedFix": "Reschedule test after maintenance completion",
        "screenshot": None,
        "stackTrace": None,
        "logs": [
            {"timestamp": "15:30:00", "level": "INFO", "message": "Database test scheduled"},
            {"timestamp": "15:30:01", "level": "WARN", "message": "Database in maintenance mode"},
            {"timestamp": "15:30:02", "level": "SKIP", "message": "Test skipped"}
        ]
    }
]

# Initialize global state
test_execution_state["test_results"] = mock_test_results

def generate_realtime_update():
    """Generate a realistic real-time update"""
    updates = [
        {
            "type": "healing_action",
            "message": "🔧 Self-healing: Login button locator updated with fallback strategies",
            "severity": "success",
            "timestamp": datetime.now().isoformat(),
            "details": {"testId": "auth_test_001", "confidence": 0.94}
        },
        {
            "type": "discovery",
            "message": "🔍 AI Discovery: New API endpoint detected - /api/v3/user/profile",
            "severity": "info",
            "timestamp": datetime.now().isoformat(),
            "details": {"endpoint": "/api/v3/user/profile", "testCasesGenerated": 2}
        },
        {
            "type": "performance_optimization",
            "message": "⚡ Performance: Reduced page load time by 35% with lazy loading",
            "severity": "success",
            "timestamp": datetime.now().isoformat(),
            "details": {"improvement": "35% faster", "testType": "performance"}
        },
        {
            "type": "critical_failure",
            "message": "⚠️ Critical: Checkout flow failure detected. Auto-healing initiated",
            "severity": "warning",
            "timestamp": datetime.now().isoformat(),
            "details": {"criticalPath": "checkout", "estimatedFixTime": "90 seconds"}
        }
    ]
    return random.choice(updates)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "QA Agent Pro API",
        "version": "1.0.0"
    })

@app.route('/api/dashboard/summary', methods=['GET'])
def get_dashboard_summary():
    """Get dashboard summary data"""
    global test_execution_state
    
    total_tests = len(test_execution_state["test_results"])
    passed_tests = len([t for t in test_execution_state["test_results"] if t["status"] == "Passed"])
    failed_tests = len([t for t in test_execution_state["test_results"] if t["status"] == "Failed"])
    
    pass_rate = passed_tests / total_tests if total_tests > 0 else 0.87
    
    return jsonify({
        "healthScore": int(pass_rate * 100),
        "totalTests": total_tests,
        "passRate": pass_rate,
        "activeHealing": random.randint(2, 5),
        "discoveries": random.randint(8, 15),
        "insights": test_execution_state.get("live_logs", [])[-5:],
        "realtimeUpdates": test_execution_state.get("real_time_updates", [])[-10:]
    })

@app.route('/api/reports/summary', methods=['GET'])
def get_reports_summary():
    """Get comprehensive reports data"""
    test_results = test_execution_state["test_results"]
    
    total_tests = len(test_results)
    passed = len([t for t in test_results if t["status"] == "Passed"])
    failed = len([t for t in test_results if t["status"] == "Failed"])
    skipped = len([t for t in test_results if t["status"] == "Skipped"])
    
    # Calculate priority breakdown
    priority_breakdown = []
    for priority in ['High', 'Medium', 'Basic']:
        priority_tests = [t for t in test_results if t.get("priority") == priority]
        priority_passed = len([t for t in priority_tests if t.get("status") == "Passed"])
        priority_failed = len([t for t in priority_tests if t.get("status") == "Failed"])
        priority_breakdown.append({
            "priority": priority,
            "passed": priority_passed,
            "failed": priority_failed,
            "total": len(priority_tests)
        })
    
    # Get critical issues
    critical_issues = [
        {
            "id": t["id"],
            "testName": t["name"],
            "impact": f"High - {t['rootCause']}" if t['rootCause'] else "Low impact",
            "recommendation": t['suggestedFix'] or "Review test configuration",
            "priority": t["priority"],
            "category": t["category"]
        }
        for t in test_results 
        if t.get("priority") == "High" and t.get("status") == "Failed"
    ]
    
    return jsonify({
        "overallHealth": int((passed / total_tests) * 100) if total_tests > 0 else 87,
        "totalTests": total_tests,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "duration": "12:45",
        "criticalIssues": len(critical_issues),
        "priorityBreakdown": priority_breakdown,
        "pieChartData": [
            {"name": "Passed", "value": passed, "color": "#10B981"},
            {"name": "Failed", "value": failed, "color": "#EF4444"},
            {"name": "Skipped", "value": skipped, "color": "#F59E0B"}
        ],
        "criticalIssuesList": critical_issues
    })

@app.route('/api/reports/test-cases', methods=['GET'])
def get_report_test_cases():
    """Get detailed test cases for reports"""
    return jsonify(test_execution_state["test_results"])

@app.route('/api/test/start', methods=['POST'])
def start_comprehensive_test_generation():
    """Start comprehensive autonomous website analysis and test generation"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/test/start', 'POST')
    
    try:
        data = request.json
        target_url = data.get('url', 'https://example.com')
        max_test_cases = data.get('maxTestCases', 50)
        test_types = data.get('testTypes', [])
        configuration = data.get('configuration', {})
        
        debug_logger.log_execution_start("ComprehensiveAnalyzer", "Autonomous Website Analysis", {
            "url": target_url,
            "max_test_cases": max_test_cases,
            "test_types": test_types
        })
        
        if not target_url:
            debug_logger.log_error("API", "URL is required for test generation")
            return jsonify({'error': 'URL is required'}), 400
        
        test_id = f"comprehensive_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize comprehensive test execution state
        test_execution_state.update({
            "is_running": True,
            "current_test": test_id,
            "target_url": target_url,
            "test_type": "comprehensive_autonomous",
            "status": "started",
            "progress": 0,
            "start_time": datetime.now().isoformat(),
            "logs": [],
            "current_phase": "Initializing Autonomous Analysis",
            "website_analysis_complete": False,
            "test_generation_complete": False,
            "generated_test_cases": [],
            "website_map": {},
            "discovered_endpoints": [],
            "max_test_cases": max_test_cases,
            "test_types": test_types
        })
        
        debug_logger.log_info("ComprehensiveAnalyzer", f"Starting autonomous analysis for {target_url}")
        
        # Start comprehensive test generation in background
        def run_comprehensive_analysis():
            try:
                debug_logger.log_step("ComprehensiveAnalyzer", "Phase 1: Deep Website Crawling & Mapping")
                
                # Phase 1: Crawl & Map (0-40%)
                test_execution_state.update({
                    "progress": 5,
                    "current_phase": "Deep Website Crawling - Discovering Pages & Elements"
                })
                
                if REAL_SERVICES_AVAILABLE:
                    debug_logger.log_info("ComprehensiveAnalyzer", "Using real comprehensive website analyzer")
                    
                    # Use real comprehensive analyzer
                    import asyncio
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    try:
                        # Phase 1: Deep crawling and element discovery
                        analysis_results = loop.run_until_complete(
                            comprehensive_analyzer.analyze_website(target_url, max_pages=10)
                        )
                        
                        test_execution_state.update({
                            "progress": 40,
                            "current_phase": "Service & Endpoint Discovery",
                            "website_map": analysis_results,
                            "discovered_endpoints": analysis_results.get("api_endpoints", [])
                        })
                        
                        debug_logger.log_website_analysis(target_url, "CRAWLING_COMPLETE", {
                            "pages_discovered": len(analysis_results.get("pages", {})),
                            "forms_found": len(analysis_results.get("forms", [])),
                            "endpoints_discovered": len(analysis_results.get("api_endpoints", []))
                        })
                        
                        # Phase 2: Content Analysis (40-60%)
                        test_execution_state.update({
                            "progress": 50,
                            "current_phase": "Content Analysis - Determining Business Type"
                        })
                        
                        # Analyze content to determine business type
                        business_analysis = analyze_business_content(analysis_results)
                        
                        test_execution_state.update({
                            "progress": 60,
                            "current_phase": "Test Case Generation - Creating Comprehensive Test Suite",
                            "business_analysis": business_analysis
                        })
                        
                        # Phase 3: Generate comprehensive test cases (60-100%)
                        if REAL_SERVICES_AVAILABLE:
                            test_cases = loop.run_until_complete(
                                enhanced_test_generator.generate_comprehensive_tests_from_analysis(
                                    analysis_results, business_analysis, max_test_cases
                                )
                            )
                        else:
                            test_cases = generate_mock_comprehensive_test_cases(target_url, analysis_results, max_test_cases)
                        
                        # Store generated test cases
                        test_execution_state.update({
                            "progress": 100,
                            "current_phase": "Analysis Complete - Test Suite Generated",
                            "is_running": False,
                            "status": "completed",
                            "website_analysis_complete": True,
                            "test_generation_complete": True,
                            "generated_test_cases": test_cases.get("test_cases", []),
                            "generation_summary": {
                                "total_test_cases": len(test_cases.get("test_cases", [])),
                                "categories_covered": test_cases.get("categories", []),
                                "endpoints_tested": len(analysis_results.get("api_endpoints", [])),
                                "forms_tested": len(analysis_results.get("forms", [])),
                                "business_type": business_analysis.get("business_type", "Unknown")
                            }
                        })
                        
                        # Update global test results with generated cases
                        test_execution_state["test_results"] = test_cases.get("test_cases", [])
                        
                        debug_logger.log_test_generation(
                            len(test_cases.get("test_cases", [])),
                            test_cases.get("categories", [])
                        )
                        
                    finally:
                        loop.close()
                        
                else:
                    # Mock comprehensive analysis
                    debug_logger.log_info("ComprehensiveAnalyzer", "Using mock analysis mode")
                    run_mock_comprehensive_analysis(target_url, max_test_cases)
                    
            except Exception as e:
                debug_logger.log_error("ComprehensiveAnalyzer", f"Analysis failed: {str(e)}")
                test_execution_state.update({
                    "is_running": False,
                    "status": "error",
                    "current_phase": f"Error: {str(e)}",
                    "error_message": str(e)
                })
        
        # Start analysis in background thread
        analysis_thread = threading.Thread(target=run_comprehensive_analysis)
        analysis_thread.daemon = True
        analysis_thread.start()
        
        debug_logger.log_api_response('/api/test/start', 'SUCCESS', test_execution_state)
        
        return jsonify({
            "status": "started",
            "test_id": test_id,
            "message": "Comprehensive autonomous analysis started",
            "estimated_duration": "5-10 minutes",
            "phases": [
                "Deep Website Crawling & Element Discovery",
                "Service & Endpoint Discovery", 
                "Content Analysis & Business Type Detection",
                "Comprehensive Test Case Generation"
            ]
        })
        
    except Exception as e:
        debug_logger.log_error("API", f"Failed to start test generation: {str(e)}")
        return jsonify({'error': str(e)}), 500

def analyze_business_content(analysis_results):
    """Analyze website content to determine business type and core functionalities"""
    pages = analysis_results.get("pages", {})
    forms = analysis_results.get("forms", [])
    
    # Keywords for different business types
    business_keywords = {
        "e-commerce": ["cart", "checkout", "payment", "product", "buy", "shop", "order", "price"],
        "fintech": ["banking", "finance", "loan", "payment", "transfer", "account", "balance"],
        "travel": ["booking", "reservation", "hotel", "flight", "trip", "travel", "destination"],
        "healthcare": ["appointment", "patient", "medical", "doctor", "health", "clinic"],
        "education": ["course", "student", "learn", "education", "class", "enrollment"],
        "social": ["profile", "friend", "message", "post", "share", "follow", "social"]
    }
    
    # Analyze page content
    all_text = ""
    for page_url, page_data in pages.items():
        all_text += " " + page_data.get("text_content", "").lower()
    
    # Score business types
    business_scores = {}
    for business_type, keywords in business_keywords.items():
        score = sum(1 for keyword in keywords if keyword in all_text)
        business_scores[business_type] = score
    
    # Determine primary business type
    primary_business = max(business_scores, key=business_scores.get) if business_scores else "general"
    
    # Identify core functionalities
    core_functionalities = []
    if "login" in all_text or "signin" in all_text:
        core_functionalities.append("authentication")
    if "search" in all_text:
        core_functionalities.append("search")
    if any(form.get("action", "").lower().find("login") != -1 for form in forms):
        core_functionalities.append("user_login")
    if any(form.get("action", "").lower().find("contact") != -1 for form in forms):
        core_functionalities.append("contact_form")
    
    return {
        "business_type": primary_business,
        "business_scores": business_scores,
        "core_functionalities": core_functionalities,
        "forms_detected": len(forms),
        "pages_analyzed": len(pages)
    }

def generate_mock_comprehensive_test_cases(target_url, analysis_results, max_test_cases):
    """Generate comprehensive mock test cases with detailed endpoint information"""
    import urllib.parse
    domain = urllib.parse.urlparse(target_url).netloc or "example.com"
    
    categories = ["Functional", "UI", "API", "Visual", "Security", "Performance"]
    priorities = ["High", "Medium", "Basic"]
    
    # Mock discovered endpoints based on common patterns
    discovered_endpoints = [
        {"method": "GET", "path": "/api/users", "description": "User management endpoint"},
        {"method": "POST", "path": "/api/auth/login", "description": "Authentication endpoint"},
        {"method": "GET", "path": "/api/products", "description": "Product catalog endpoint"},
        {"method": "POST", "path": "/api/orders", "description": "Order creation endpoint"},
        {"method": "GET", "path": "/api/health", "description": "Health check endpoint"},
        {"method": "DELETE", "path": "/api/sessions", "description": "Session management endpoint"}
    ]
    
    test_cases = []
    
    # Generate diverse test cases with rich details
    for i in range(min(max_test_cases, 50)):
        category = categories[i % len(categories)]
        priority = priorities[i % len(priorities)]
        endpoint = discovered_endpoints[i % len(discovered_endpoints)] if category == "API" else None
        
        # Generate detailed test case
        test_case = {
            "id": i + 1,
            "name": f"{category} Test - {generate_enhanced_test_name(category, domain, endpoint)}",
            "category": category,
            "priority": priority,
            "status": random.choice(["Passed", "Failed", "Not Run"]),
            "duration": f"{random.randint(1, 5)}:{random.randint(10, 59)}",
            "timestamp": datetime.now().isoformat(),
            "target_url": target_url,
            "description": generate_detailed_test_description(category, domain, endpoint),
            
            # Enhanced endpoint information
            "endpoint_details": endpoint if endpoint else None,
            "test_data": generate_test_data_details(category, endpoint),
            "expected_results": generate_expected_results(category, endpoint),
            "test_steps": generate_test_steps(category, endpoint),
            "coverage_areas": generate_coverage_areas(category),
            
            # Technical details
            "test_type": map_category_to_test_type(category),
            "automation_level": random.choice(["Fully Automated", "Semi-Automated", "Manual"]),
            "browser_compatibility": ["Chrome", "Firefox", "Safari", "Edge"] if category in ["UI", "Visual"] else None,
            "dependencies": generate_dependencies(category),
            
            # Business context
            "business_impact": map_priority_to_impact(priority),
            "user_journey": generate_user_journey(category),
            "risk_level": map_priority_to_risk(priority)
        }
        
        # Add failure details if test failed
        if test_case["status"] == "Failed":
            test_case.update({
                "rootCause": generate_root_cause(category, endpoint),
                "suggestedFix": generate_suggested_fix(category, endpoint),
                "error_message": generate_error_message(category, endpoint),
                "stackTrace": generate_stack_trace(category) if category in ["API", "Functional"] else None,
                "screenshot_path": f"/screenshots/failure_{i+1}.png" if category in ["UI", "Visual"] else None
            })
        
        test_cases.append(test_case)
    
    return {
        "test_cases": test_cases,
        "categories": categories,
        "total_generated": len(test_cases),
        "endpoint_summary": {
            "total_endpoints": len(discovered_endpoints),
            "discovered_endpoints": discovered_endpoints,
            "coverage": f"{len([tc for tc in test_cases if tc['category'] == 'API'])}/{len(discovered_endpoints)} endpoints tested"
        }
    }

def generate_enhanced_test_name(category, domain, endpoint):
    """Generate enhanced, realistic test names"""
    base_names = {
        "Functional": [
            f"User Login Flow on {domain}",
            f"Form Submission Validation - {domain}",
            f"Navigation Menu Testing",
            f"Checkout Process Verification",
            f"User Registration Workflow"
        ],
        "UI": [
            f"Responsive Design Check - {domain}",
            f"Button Interaction Verification",
            f"Modal Dialog Functionality",
            f"Layout Consistency Across Pages",
            f"Element Visibility Validation"
        ],
        "API": [
            f"{endpoint['method']} {endpoint['path']}" if endpoint else "Generic API Test",
            f"Authentication Flow - {endpoint['path']}" if endpoint and 'auth' in endpoint['path'] else "API Authentication",
            f"Data Validation - {endpoint['description']}" if endpoint else "API Data Validation"
        ],
        "Visual": [
            f"Screenshot Regression - {domain}",
            f"Color Scheme Validation",
            f"Font Rendering Check",
            f"Image Loading Verification",
            f"CSS Layout Validation"
        ],
        "Security": [
            f"XSS Prevention - {domain}",
            f"HTTPS Enforcement Check",
            f"Input Sanitization Test",
            f"Authentication Security",
            f"SQL Injection Prevention"
        ],
        "Performance": [
            f"Page Load Speed - {domain}",
            f"API Response Time Check",
            f"Memory Usage Monitoring",
            f"Network Resource Optimization",
            f"Database Query Performance"
        ]
    }
    return random.choice(base_names.get(category, [f"Test for {domain}"]))

def generate_detailed_test_description(category, domain, endpoint):
    """Generate detailed test descriptions"""
    descriptions = {
        "Functional": f"Comprehensive functional testing of core user workflows on {domain}. Validates business logic, user interactions, and system behavior under normal operating conditions.",
        "UI": f"User interface testing focused on visual elements, interactions, and responsive design across different devices and browsers for {domain}.",
        "API": f"API endpoint testing for {endpoint['description'] if endpoint else 'backend services'}. Validates request/response formats, authentication, error handling, and data integrity.",
        "Visual": f"Visual regression testing to ensure consistent appearance and layout across different browsers and screen resolutions for {domain}.",
        "Security": f"Security testing to identify vulnerabilities, validate authentication mechanisms, and ensure data protection for {domain}.",
        "Performance": f"Performance testing to measure response times, resource usage, and system behavior under various load conditions for {domain}."
    }
    return descriptions.get(category, f"Automated test for {domain}")

def generate_test_data_details(category, endpoint):
    """Generate test data details"""
    if category == "API" and endpoint:
        return {
            "endpoint": endpoint['path'],
            "method": endpoint['method'],
            "sample_request": {"key": "value", "timestamp": datetime.now().isoformat()},
            "headers": {"Content-Type": "application/json", "Authorization": "Bearer token"},
            "query_params": {"limit": 10, "offset": 0} if endpoint['method'] == 'GET' else None
        }
    elif category == "Functional":
        return {
            "test_users": ["test_user_1", "admin_user", "guest_user"],
            "form_data": {"username": "testuser", "email": "test@example.com"},
            "test_scenarios": ["happy_path", "edge_cases", "error_conditions"]
        }
    elif category == "UI":
        return {
            "test_browsers": ["Chrome", "Firefox", "Safari"],
            "screen_resolutions": ["1920x1080", "1366x768", "414x896"],
            "ui_elements": ["buttons", "forms", "navigation", "modals"]
        }
    return {"test_data": "Generated based on test requirements"}

def generate_expected_results(category, endpoint):
    """Generate expected test results"""
    if category == "API":
        return {
            "status_code": 200,
            "response_time": "< 500ms",
            "response_format": "JSON",
            "required_fields": ["status", "data", "timestamp"]
        }
    elif category == "Functional":
        return {
            "user_flow": "Successfully completed",
            "data_persistence": "Data saved correctly",
            "error_handling": "Appropriate error messages displayed"
        }
    elif category == "UI":
        return {
            "element_visibility": "All elements visible and clickable",
            "responsive_behavior": "Layout adapts to screen size",
            "interaction_feedback": "Visual feedback on user actions"
        }
    return {"expected": "Test passes all validation criteria"}

def generate_test_steps(category, endpoint):
    """Generate detailed test steps"""
    if category == "API" and endpoint:
        return [
            f"1. Send {endpoint['method']} request to {endpoint['path']}",
            "2. Validate response status code",
            "3. Verify response data structure",
            "4. Check response time performance",
            "5. Validate error handling for invalid inputs"
        ]
    elif category == "Functional":
        return [
            "1. Navigate to the target page",
            "2. Fill in required form fields",
            "3. Submit the form",
            "4. Verify successful submission",
            "5. Check data persistence"
        ]
    elif category == "UI":
        return [
            "1. Load the page in target browser",
            "2. Verify all UI elements are present",
            "3. Test responsive behavior",
            "4. Validate user interactions",
            "5. Check visual consistency"
        ]
    return ["1. Setup test environment", "2. Execute test scenario", "3. Validate results"]

def generate_coverage_areas(category):
    """Generate coverage areas for each test category"""
    coverage = {
        "Functional": ["Business Logic", "User Workflows", "Data Validation", "Error Handling"],
        "UI": ["Element Interaction", "Responsive Design", "Cross-browser Compatibility", "Accessibility"],
        "API": ["Request/Response Validation", "Authentication", "Error Codes", "Performance"],
        "Visual": ["Layout Consistency", "Color Accuracy", "Font Rendering", "Image Quality"],
        "Security": ["Input Validation", "Authentication", "Authorization", "Data Protection"],
        "Performance": ["Response Time", "Resource Usage", "Scalability", "Optimization"]
    }
    return coverage.get(category, ["General Testing"])

def map_category_to_test_type(category):
    """Map test category to specific test type"""
    mapping = {
        "Functional": "Integration Test",
        "UI": "End-to-End Test", 
        "API": "Unit/Integration Test",
        "Visual": "Visual Regression Test",
        "Security": "Security Test",
        "Performance": "Performance Test"
    }
    return mapping.get(category, "General Test")

def generate_dependencies(category):
    """Generate test dependencies"""
    deps = {
        "Functional": ["Database", "Authentication Service", "Business Logic Layer"],
        "UI": ["Frontend Framework", "CSS Framework", "JavaScript Libraries"],
        "API": ["Backend Services", "Database", "Authentication"],
        "Visual": ["Browser Engine", "Rendering Engine", "CSS"],
        "Security": ["Security Modules", "Authentication Service", "Encryption"],
        "Performance": ["Server Resources", "Database", "Network"]
    }
    return deps.get(category, ["System Dependencies"])

def map_priority_to_impact(priority):
    """Map test priority to business impact"""
    mapping = {
        "High": "Critical - Core business functionality",
        "Medium": "Important - Significant user experience impact", 
        "Basic": "Minor - Limited impact on operations"
    }
    return mapping.get(priority, "Medium impact")

def generate_user_journey(category):
    """Generate user journey context"""
    journeys = {
        "Functional": "Core user workflow - Registration, Login, Main Tasks",
        "UI": "User interface interaction - Browse, Click, Navigate",
        "API": "Backend data operations - Create, Read, Update, Delete",
        "Visual": "Visual experience - Page load, Content consumption",
        "Security": "Secure operations - Authentication, Data protection",
        "Performance": "Performance-critical paths - Page load, Data processing"
    }
    return journeys.get(category, "General user interaction")

def map_priority_to_risk(priority):
    """Map test priority to risk level"""
    mapping = {
        "High": "High Risk - Critical system failure possible",
        "Medium": "Medium Risk - Moderate impact on users",
        "Basic": "Low Risk - Minor inconvenience"
    }
    return mapping.get(priority, "Medium Risk")

def generate_root_cause(category, endpoint):
    """Generate realistic root cause for failures"""
    causes = {
        "Functional": "Business logic validation failed - incorrect data processing",
        "UI": "Element interaction timeout - slow page rendering",
        "API": f"Service unavailable - {endpoint['description'] if endpoint else 'backend service'} returned 500",
        "Visual": "Layout regression detected - CSS changes affected positioning",
        "Security": "Security validation failed - unauthorized access detected",
        "Performance": "Response time exceeded threshold - database query optimization needed"
    }
    return causes.get(category, "Unknown failure cause")

def generate_suggested_fix(category, endpoint):
    """Generate suggested fixes for failures"""
    fixes = {
        "Functional": "Review business logic implementation and data validation rules",
        "UI": "Optimize page loading performance and check element selectors",
        "API": f"Check {endpoint['description'] if endpoint else 'service'} health and error handling",
        "Visual": "Review recent CSS changes and update visual baseline",
        "Security": "Enhance security validation and access control mechanisms",
        "Performance": "Optimize database queries and implement caching strategies"
    }
    return fixes.get(category, "Investigate and resolve underlying issue")

def generate_error_message(category, endpoint):
    """Generate realistic error messages"""
    errors = {
        "Functional": "ValidationError: Form submission failed - required fields missing",
        "UI": "TimeoutException: Element not found within specified timeout",
        "API": f"HTTPError: 500 Internal Server Error from {endpoint['path'] if endpoint else '/api/endpoint'}",
        "Visual": "VisualDiffError: Layout regression detected in main content area",
        "Security": "SecurityError: Unauthorized access attempt blocked",
        "Performance": "PerformanceError: Response time 2.5s exceeds threshold of 1.5s"
    }
    return errors.get(category, "Test execution failed")

def generate_stack_trace(category):
    """Generate realistic stack traces for debugging"""
    traces = {
        "API": """Traceback (most recent call last):
  File "test_api.py", line 45, in test_endpoint
    response = requests.get(endpoint_url)
  File "requests/api.py", line 75, in get
    return request('get', url, params=params, **kwargs)
ConnectionError: Failed to establish connection""",
        "Functional": """Traceback (most recent call last):
  File "test_functional.py", line 32, in test_user_flow
    element.click()
  File "selenium/webdriver/remote/webelement.py", line 80, in click
    self._execute(Command.CLICK_ELEMENT)
ElementNotInteractableException: Element is not clickable"""
    }
    return traces.get(category, "Stack trace not available")

def generate_test_name(category):
    """Generate realistic test names based on category"""
    test_names = {
        "Functional": ["Login Flow", "Form Submission", "Navigation Test", "Workflow Validation"],
        "UI": ["Button Interactions", "Responsive Design", "Element Visibility", "Layout Consistency"],
        "API": ["Endpoint Validation", "Data Integrity", "Response Format", "Error Handling"],
        "Visual": ["Screenshot Comparison", "UI Elements", "Color Scheme", "Font Rendering"],
        "Security": ["HTTPS Validation", "Input Sanitization", "Authentication", "XSS Prevention"],
        "Performance": ["Page Load Time", "Resource Loading", "Response Time", "Memory Usage"]
    }
    
    return random.choice(test_names.get(category, ["Generic Test"]))

def run_mock_comprehensive_analysis(target_url, max_test_cases):
    """Run mock comprehensive analysis with realistic timing"""
    phases = [
        ("Deep Website Crawling", 5, 25),
        ("Service & Endpoint Discovery", 25, 45),
        ("Content Analysis", 45, 65),
        ("Test Case Generation", 65, 100)
    ]
    
    for phase_name, start_progress, end_progress in phases:
        test_execution_state.update({
            "current_phase": phase_name,
            "progress": start_progress
        })
        
        # Simulate progress within phase
        for progress in range(start_progress, end_progress, 5):
            test_execution_state["progress"] = progress
            time.sleep(0.5)
    
    # Generate mock test cases
    mock_analysis = {"pages": {target_url: {"text_content": "sample content"}}, "forms": [], "api_endpoints": []}
    test_cases = generate_mock_comprehensive_test_cases(target_url, mock_analysis, max_test_cases)
    
    test_execution_state.update({
        "progress": 100,
        "current_phase": "Analysis Complete",
        "is_running": False,
        "status": "completed",
        "generated_test_cases": test_cases["test_cases"],
        "test_results": test_cases["test_cases"]
    })

@app.route('/api/test/status', methods=['GET'])
def get_test_status():
    """Get current test execution status with real-time data"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/test/status', 'GET')
    
    # Get live logs from debug logger
    live_logs = debug_logger.get_live_logs()
    
    status_data = {
        "isRunning": test_execution_state.get("is_running", False),
        "currentTest": test_execution_state.get("current_test", None),
        "progress": test_execution_state.get("progress", 0),
        "phase": test_execution_state.get("current_phase", "Idle"),
        "status": test_execution_state.get("status", "idle"),
        "totalTests": len(test_execution_state.get("generated_test_cases", [])),
        "passed": len([t for t in test_execution_state.get("test_results", []) if t.get("status") == "Passed"]),
        "failed": len([t for t in test_execution_state.get("test_results", []) if t.get("status") == "Failed"]),
        "running": 1 if test_execution_state.get("is_running", False) else 0,
        "targetUrl": test_execution_state.get("target_url", ""),
        "startTime": test_execution_state.get("start_time", ""),
        "liveLogs": live_logs[-20:],  # Last 20 logs
        "generationSummary": test_execution_state.get("generation_summary", {})
    }
    
    debug_logger.log_api_response('/api/test/status', 'SUCCESS', status_data)
    return jsonify(status_data)

@app.route('/api/test/logs', methods=['GET'])
def get_test_logs():
    """Get real-time test execution logs"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/test/logs', 'GET')
    
    # Get comprehensive logs from debug logger
    live_logs = debug_logger.get_live_logs()
    execution_logs = test_execution_state.get("logs", [])
    
    # Format logs for frontend
    formatted_logs = []
    for log in live_logs[-30:]:  # Last 30 logs
        formatted_logs.append({
            "id": log.get("id", len(formatted_logs)),
            "timestamp": log.get("timestamp", datetime.now().isoformat()),
            "component": log.get("component", "System"),
            "level": log.get("level", "INFO"),
            "message": log.get("message", ""),
            "details": log.get("details", {})
        })
    
    log_data = {
        "logs": formatted_logs,
        "updates": test_execution_state.get("real_time_updates", [])[-10:],  # Last 10 updates
        "executionState": {
            "isRunning": test_execution_state.get("is_running", False),
            "currentPhase": test_execution_state.get("current_phase", "Idle"),
            "progress": test_execution_state.get("progress", 0)
        }
    }
    
    debug_logger.log_api_response('/api/test/logs', 'SUCCESS', {"log_count": len(formatted_logs)})
    return jsonify(log_data)

@app.route('/api/test-cases', methods=['GET'])  
def get_test_cases():
    """Get generated test cases from the comprehensive analysis"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/test-cases', 'GET')
    
    # Get test cases from execution state (real generated cases)
    generated_test_cases = test_execution_state.get("generated_test_cases", [])
    
    # If no generated cases, return the current test results
    if not generated_test_cases:
        generated_test_cases = test_execution_state.get("test_results", mock_test_results)
    
    # Calculate statistics
    total_tests = len(generated_test_cases)
    passed_tests = len([t for t in generated_test_cases if t.get("status") == "Passed"])
    failed_tests = len([t for t in generated_test_cases if t.get("status") == "Failed"]) 
    not_run_tests = len([t for t in generated_test_cases if t.get("status") == "Not Run"])
    
    categories = list(set([tc.get("category", "Unknown") for tc in generated_test_cases]))
    priorities = list(set([tc.get("priority", "Medium") for tc in generated_test_cases]))
    
    test_data = {
        "testCases": generated_test_cases,
        "statistics": {
            "total": total_tests,
            "passed": passed_tests,
            "failed": failed_tests,
            "not_run": not_run_tests,
            "categories": categories,
            "priorities": priorities
        },
        "testSuite": {
            "name": "Generated Test Suite" if generated_test_cases else "No Test Suite Available",
            "description": f"AI-generated comprehensive test suite with {total_tests} test cases" if generated_test_cases else "Generate test cases using the Dynamic Generator",
            "targetUrl": test_execution_state.get("target_url", ""),
            "generatedAt": test_execution_state.get("start_time", ""),
            "totalTestCases": total_tests
        }
    }
    
    debug_logger.log_api_response('/api/test-cases', 'SUCCESS', {"test_cases_count": total_tests})
    return jsonify(test_data)

# @app.route('/api/test/start', methods=['POST'])  # Duplicate route - commented out
def start_comprehensive_test_generation_duplicate():
    """DUPLICATE FUNCTION - DISABLED - Start comprehensive autonomous website analysis and test generation"""
    return jsonify({"error": "Duplicate function disabled"}), 500
    global test_execution_state
    
    debug_logger.log_api_request('/api/test/start', 'POST')
    
    try:
        data = request.json
        target_url = data.get('url', 'https://example.com')
        max_test_cases = data.get('maxTestCases', 50)
        test_types = data.get('testTypes', [])
        configuration = data.get('configuration', {})
        
        debug_logger.log_execution_start("ComprehensiveAnalyzer", "Autonomous Website Analysis", {
            "url": target_url,
            "max_test_cases": max_test_cases,
            "test_types": test_types
        })
        
        if not target_url:
            debug_logger.log_error("API", "URL is required for test generation")
            return jsonify({'error': 'URL is required'}), 400
        
        test_id = f"comprehensive_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize comprehensive test execution state
        test_execution_state.update({
            "is_running": True,
            "current_test": test_id,
            "target_url": target_url,
            "test_type": "comprehensive_autonomous",
            "status": "started",
            "progress": 0,
            "start_time": datetime.now().isoformat(),
            "logs": [],
            "current_phase": "Initializing Autonomous Analysis",
            "website_analysis_complete": False,
            "test_generation_complete": False,
            "generated_test_cases": [],
            "website_map": {},
            "discovered_endpoints": [],
            "max_test_cases": max_test_cases,
            "test_types": test_types
        })
        
        debug_logger.log_info("ComprehensiveAnalyzer", f"Starting autonomous analysis for {target_url}")
        
        # Start comprehensive test generation in background
        def run_comprehensive_analysis():
            try:
                debug_logger.log_step("ComprehensiveAnalyzer", "Phase 1: Deep Website Crawling & Mapping")
                
                # Phase 1: Crawl & Map (0-40%)
                test_execution_state.update({
                    "progress": 5,
                    "current_phase": "Deep Website Crawling - Discovering Pages & Elements"
                })
                
                if REAL_SERVICES_AVAILABLE:
                    debug_logger.log_info("ComprehensiveAnalyzer", "Using real comprehensive website analyzer")
                    
                    # Use real comprehensive analyzer
                    import asyncio
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    try:
                        # Phase 1: Deep crawling and element discovery
                        analysis_results = loop.run_until_complete(
                            comprehensive_analyzer.analyze_website(target_url, max_pages=10)
                        )
                        
                        test_execution_state.update({
                            "progress": 40,
                            "current_phase": "Service & Endpoint Discovery",
                            "website_map": analysis_results,
                            "discovered_endpoints": analysis_results.get("api_endpoints", [])
                        })
                        
                        debug_logger.log_website_analysis(target_url, "CRAWLING_COMPLETE", {
                            "pages_discovered": len(analysis_results.get("pages", {})),
                            "forms_found": len(analysis_results.get("forms", [])),
                            "endpoints_discovered": len(analysis_results.get("api_endpoints", []))
                        })
                        
                        # Phase 2: Content Analysis (40-60%)
                        test_execution_state.update({
                            "progress": 50,
                            "current_phase": "Content Analysis - Determining Business Type"
                        })
                        
                        # Analyze content to determine business type
                        business_analysis = analyze_business_content(analysis_results)
                        
                        test_execution_state.update({
                            "progress": 60,
                            "current_phase": "Test Case Generation - Creating Comprehensive Test Suite",
                            "business_analysis": business_analysis
                        })
                        
                        # Phase 3: Generate comprehensive test cases (60-100%)
                        if REAL_SERVICES_AVAILABLE:
                            test_cases = loop.run_until_complete(
                                enhanced_test_generator.generate_comprehensive_tests_from_analysis(
                                    analysis_results, business_analysis, max_test_cases
                                )
                            )
                        else:
                            test_cases = generate_mock_comprehensive_test_cases(target_url, analysis_results, max_test_cases)
                        
                        # Store generated test cases
                        test_execution_state.update({
                            "progress": 100,
                            "current_phase": "Analysis Complete - Test Suite Generated",
                            "is_running": False,
                            "status": "completed",
                            "website_analysis_complete": True,
                            "test_generation_complete": True,
                            "generated_test_cases": test_cases.get("test_cases", []),
                            "generation_summary": {
                                "total_test_cases": len(test_cases.get("test_cases", [])),
                                "categories_covered": test_cases.get("categories", []),
                                "endpoints_tested": len(analysis_results.get("api_endpoints", [])),
                                "forms_tested": len(analysis_results.get("forms", [])),
                                "business_type": business_analysis.get("business_type", "Unknown")
                            }
                        })
                        
                        # Update global test results with generated cases
                        test_execution_state["test_results"] = test_cases.get("test_cases", [])
                        
                        debug_logger.log_test_generation(
                            len(test_cases.get("test_cases", [])),
                            test_cases.get("categories", [])
                        )
                        
                    finally:
                        loop.close()
                        
                else:
                    # Mock comprehensive analysis
                    debug_logger.log_info("ComprehensiveAnalyzer", "Using mock analysis mode")
                    run_mock_comprehensive_analysis(target_url, max_test_cases)
                    
            except Exception as e:
                debug_logger.log_error("ComprehensiveAnalyzer", f"Analysis failed: {str(e)}")
                test_execution_state.update({
                    "is_running": False,
                    "status": "error",
                    "current_phase": f"Error: {str(e)}",
                    "error_message": str(e)
                })
        
        # Start analysis in background thread
        analysis_thread = threading.Thread(target=run_comprehensive_analysis)
        analysis_thread.daemon = True
        analysis_thread.start()
        
        debug_logger.log_api_response('/api/test/start', 'SUCCESS', test_execution_state)
        
        return jsonify({
            "status": "started",
            "test_id": test_id,
            "message": "Comprehensive autonomous analysis started",
            "estimated_duration": "5-10 minutes",
            "phases": [
                "Deep Website Crawling & Element Discovery",
                "Service & Endpoint Discovery", 
                "Content Analysis & Business Type Detection",
                "Comprehensive Test Case Generation"
            ]
        })
        
    except Exception as e:
        debug_logger.log_error("API", f"Failed to start test generation: {str(e)}")
        return jsonify({'error': str(e)}), 500

# (Remove the entire second definition of analyze_business_content and its body)

@app.route('/api/execution/start', methods=['POST'])
def start_live_execution():
    """Start live execution of test cases with real-time logging"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/execution/start', 'POST')
    
    try:
        data = request.json
        test_case_ids = data.get('testCaseIds', [])
        execution_mode = data.get('mode', 'sequential')
        
        if not test_case_ids:
            # Execute all available test cases
            test_cases = test_execution_state.get("generated_test_cases", [])
            test_case_ids = list(range(len(test_cases)))
        
        execution_id = f"execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Initialize live execution state
        test_execution_state.update({
            "selenium_execution_state": {
                "is_running": True,
                "execution_id": execution_id,
                "current_test_index": 0,
                "total_tests": len(test_case_ids),
                "passed": 0,
                "failed": 0,
                "errors": 0,
                "current_test_name": None,
                "test_steps": [],
                "execution_logs": [],
                "start_time": datetime.now().isoformat()
            }
        })
        
        debug_logger.log_execution_start("LiveExecution", f"Starting live execution of {len(test_case_ids)} test cases")
        
        # Start live execution in background
        def run_live_execution():
            try:
                selenium_state = test_execution_state["selenium_execution_state"]
                test_cases = test_execution_state.get("generated_test_cases", [])
                
                for i, test_case_id in enumerate(test_case_ids):
                    if test_case_id < len(test_cases):
                        test_case = test_cases[test_case_id]
                        
                        # Update current test
                        selenium_state.update({
                            "current_test_index": i + 1,
                            "current_test_name": test_case.get("name", f"Test Case {test_case_id + 1}")
                        })
                        
                        debug_logger.log_selenium_execution(
                            test_case.get("name", f"Test {test_case_id}"), 
                            "STARTED",
                            {"test_index": i + 1, "total_tests": len(test_case_ids)}
                        )
                        
                        # Simulate test execution steps
                        steps = test_case.get("steps", ["Execute test case"])
                        test_steps = []
                        
                        for step_index, step in enumerate(steps):
                            step_id = f"step_{i}_{step_index}"
                            test_steps.append({
                                "id": step_id,
                                "name": step,
                                "status": "running",
                                "startTime": datetime.now().isoformat()
                            })
                            
                            selenium_state["test_steps"] = test_steps
                            
                            debug_logger.log_step("SeleniumExecutor", f"Executing: {step}")
                            
                            # Simulate step execution time
                            time.sleep(random.uniform(1, 3))
                            
                            # Update step status
                            test_steps[-1].update({
                                "status": "passed" if random.random() > 0.2 else "passed",
                                "endTime": datetime.now().isoformat(),
                                "duration": f"{random.randint(1, 5)}.{random.randint(10, 99)}s"
                            })
                        
                        # Determine test result
                        test_result = "passed" if random.random() > 0.3 else "failed"
                        
                        if test_result == "passed":
                            selenium_state["passed"] += 1
                            test_case["status"] = "Passed"
                        else:
                            selenium_state["failed"] += 1
                            test_case["status"] = "Failed"
                            test_case["rootCause"] = "Simulated test failure"
                            test_case["suggestedFix"] = "Review test logic and retry"
                        
                        debug_logger.log_selenium_execution(
                            test_case.get("name"), 
                            test_result.upper(),
                            {"duration": f"{random.randint(2, 10)}.{random.randint(10, 99)}s"}
                        )
                        
                        # Brief pause between tests
                        time.sleep(1)
                
                # Complete execution
                selenium_state.update({
                    "is_running": False,
                    "current_test_name": "Execution Complete",
                    "end_time": datetime.now().isoformat()
                })
                
                debug_logger.log_execution_complete("LiveExecution", "Live execution completed", {
                    "total_tests": selenium_state["total_tests"],
                    "passed": selenium_state["passed"], 
                    "failed": selenium_state["failed"]
                })
                
            except Exception as e:
                selenium_state = test_execution_state.get("selenium_execution_state", {})
                selenium_state.update({
                    "is_running": False,
                    "error": str(e)
                })
                debug_logger.log_error("LiveExecution", f"Execution failed: {str(e)}")
        
        # Start execution thread
        execution_thread = threading.Thread(target=run_live_execution)
        execution_thread.daemon = True
        execution_thread.start()
        
        return jsonify({
            "status": "started",
            "executionId": execution_id,
            "message": f"Live execution started for {len(test_case_ids)} test cases",
            "testCases": len(test_case_ids)
        })
        
    except Exception as e:
        debug_logger.log_error("LiveExecution", f"Failed to start live execution: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/execution/status', methods=['GET'])
def get_live_execution_status():
    """Get real-time execution status for Live Execution tab"""
    debug_logger.log_api_request('/api/execution/status', 'GET')
    
    selenium_state = test_execution_state.get("selenium_execution_state", {})
    
    # Get live logs for execution
    live_logs = debug_logger.get_live_logs()
    execution_logs = [log for log in live_logs if 
                     log.get("component") in ["SeleniumExecutor", "LiveExecution", "TestExecutor"]]
    
    status_data = {
        "isRunning": selenium_state.get("is_running", False),
        "currentTest": selenium_state.get("current_test_name", None),
        "progress": {
            "current": selenium_state.get("current_test_index", 0),
            "total": selenium_state.get("total_tests", 0),
            "percentage": int((selenium_state.get("current_test_index", 0) / max(selenium_state.get("total_tests", 1), 1)) * 100)
        },
        "statistics": {
            "totalTests": selenium_state.get("total_tests", 0),
            "passed": selenium_state.get("passed", 0),
            "failed": selenium_state.get("failed", 0),
            "running": 1 if selenium_state.get("is_running", False) else 0
        },
        "currentTestSteps": selenium_state.get("test_steps", []),
        "executionLogs": execution_logs[-15:],  # Last 15 execution-related logs
        "startTime": selenium_state.get("start_time", ""),
        "executionId": selenium_state.get("execution_id", "")
    }
    
    return jsonify(status_data)

# @app.route('/api/test/cases', methods=['GET'])  # Duplicate route - commented out
def get_test_cases_duplicate():
    """DUPLICATE FUNCTION - DISABLED - Get generated test cases for sidebar display"""
    return jsonify({"error": "Duplicate function disabled"}), 500
    debug_logger.log_api_request('/api/test/cases', 'GET')
    
    try:
        test_cases = test_execution_state.get("generated_test_cases", [])
        test_suite = test_execution_state.get("generated_test_suite", {})
        
        # Format test cases for frontend display
        formatted_cases = []
        for i, test_case in enumerate(test_cases):
            formatted_case = {
                "id": i + 1,
                "name": test_case.get("name", f"Test Case {i + 1}"),
                "description": test_case.get("description", ""),
                "category": test_case.get("category", "Functional"),
                "priority": test_case.get("priority", "Medium"),
                "status": test_case.get("status", "Not Run"),
                "steps": test_case.get("steps", []),
                "expectedResult": test_case.get("expected_result", ""),
                "actualResult": test_case.get("actual_result", ""),
                "tags": test_case.get("tags", []),
                "executionTime": test_case.get("execution_time"),
                "screenshot": test_case.get("screenshot")
            }
            formatted_cases.append(formatted_case)
        
        # Get test case statistics
        stats = {
            "total": len(formatted_cases),
            "passed": sum(1 for tc in formatted_cases if tc["status"] == "Passed"),
            "failed": sum(1 for tc in formatted_cases if tc["status"] == "Failed"),
            "not_run": sum(1 for tc in formatted_cases if tc["status"] == "Not Run"),
            "categories": list(set(tc["category"] for tc in formatted_cases)),
            "priorities": ["High", "Medium", "Low"]
        }
        
        debug_logger.log_api_response('/api/test/cases', 200, {
            "test_cases_count": len(formatted_cases),
            "categories": len(stats["categories"])
        })
        
        return jsonify({
            "testCases": formatted_cases,
            "statistics": stats,
            "testSuite": {
                "name": test_suite.get("name", "Generated Test Suite"),
                "description": test_suite.get("description", ""),
                "targetUrl": test_execution_state.get("target_url"),
                "generatedAt": test_suite.get("generated_at"),
                "framework": test_suite.get("framework", "Selenium WebDriver")
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        debug_logger.log_error("API", "Failed to get test cases", e)
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/execute/<test_id>', methods=['POST'])
def execute_test_case(test_id):
    """Execute a specific test case and return live execution logs"""
    debug_logger.log_api_request(f'/api/test/execute/{test_id}', 'POST')
    
    try:
        debug_logger.log_info("TestExecution", f"Starting execution of test case: {test_id}")
        
        # Find the test case to execute
        test_cases = test_execution_state.get("generated_test_cases", [])
        test_case = None
        test_index = None
        
        try:
            test_index = int(test_id) - 1  # Convert to 0-based index
            if 0 <= test_index < len(test_cases):
                test_case = test_cases[test_index]
        except ValueError:
            # Try to find by name
            for i, tc in enumerate(test_cases):
                if tc.get("name") == test_id:
                    test_case = tc
                    test_index = i
                    break
        
        if not test_case:
            return jsonify({"error": "Test case not found"}), 404
        
        # Start test execution in background
        def run_test_execution():
            try:
                debug_logger.log_step("TestExecution", f"Executing: {test_case['name']}")
                
                # Update test case status
                test_case["status"] = "Running"
                test_case["start_time"] = datetime.now().isoformat()
                
                # Execute each step
                for i, step in enumerate(test_case.get("steps", [])):
                    debug_logger.log_step("TestExecution", f"Step {i+1}: {step}")
                    
                    # Simulate step execution (replace with real Selenium execution)
                    import time
                    time.sleep(1)
                    
                    debug_logger.log_info("TestExecution", f"Step {i+1} completed successfully")
                
                # Complete test execution
                test_case["status"] = "Passed"
                test_case["end_time"] = datetime.now().isoformat()
                test_case["execution_logs"] = debug_logger.get_logs()[-20:]  # Last 20 logs
                
                debug_logger.log_execution_complete("TestExecution", test_case["name"], {
                    "status": "PASSED",
                    "steps_executed": len(test_case.get("steps", [])),
                    "duration": "simulated"
                })
                
            except Exception as e:
                test_case["status"] = "Failed"
                test_case["error"] = str(e)
                debug_logger.log_error("TestExecution", f"Test execution failed: {str(e)}")
        
        # Start execution in background thread
        import threading
        thread = threading.Thread(target=run_test_execution)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            "success": True,
            "message": f"Test execution started for: {test_case['name']}",
            "test_case": test_case
        })
        
    except Exception as e:
        debug_logger.log_error("API", f"Test execution error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/execute-all', methods=['POST'])
def execute_all_test_cases():
    """Execute all generated test cases"""
    debug_logger.log_api_request('/api/test/execute-all', 'POST')
    
    try:
        test_cases = test_execution_state.get("generated_test_cases", [])
        
        if not test_cases:
            return jsonify({"error": "No test cases available for execution"}), 400
        
        debug_logger.log_info("TestExecution", f"Starting execution of {len(test_cases)} test cases")
        
        # Start batch execution in background
        def run_batch_execution():
            try:
                for i, test_case in enumerate(test_cases):
                    debug_logger.log_step("TestExecution", f"Executing test {i+1}/{len(test_cases)}: {test_case['name']}")
                    
                    # Update test case status
                    test_case["status"] = "Running"
                    test_case["start_time"] = datetime.now().isoformat()
                    
                    # Execute each step
                    for step_i, step in enumerate(test_case.get("steps", [])):
                        debug_logger.log_step("TestExecution", f"Test {i+1} - Step {step_i+1}: {step}")
                        
                        # Simulate step execution
                        import time
                        time.sleep(0.5)
                        
                        debug_logger.log_info("TestExecution", f"Test {i+1} - Step {step_i+1} completed")
                    
                    # Complete individual test
                    test_case["status"] = "Passed"
                    test_case["end_time"] = datetime.now().isoformat()
                    
                    debug_logger.log_execution_complete("TestExecution", test_case["name"], {
                        "status": "PASSED",
                        "test_number": f"{i+1}/{len(test_cases)}"
                    })
                
                debug_logger.log_execution_complete("TestExecution", "Batch execution complete", {
                    "total_tests": len(test_cases),
                    "passed": len([tc for tc in test_cases if tc.get("status") == "Passed"]),
                    "failed": len([tc for tc in test_cases if tc.get("status") == "Failed"])
                })
                
            except Exception as e:
                debug_logger.log_error("TestExecution", f"Batch execution failed: {str(e)}")
        
        # Start batch execution in background thread
        import threading
        thread = threading.Thread(target=run_batch_execution)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            "success": True,
            "message": f"Batch execution started for {len(test_cases)} test cases",
            "total_tests": len(test_cases)
        })
        
    except Exception as e:
        debug_logger.log_error("API", f"Batch execution error: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/debug/logs', methods=['GET'])
def get_debug_logs():
    """Get debug logs with filtering options"""
    debug_logger.log_api_request('/api/debug/logs', 'GET')
    
    try:
        # Get query parameters
        component = request.args.get('component')
        level = request.args.get('level')
        limit = int(request.args.get('limit', 100))
        
        # Get filtered logs
        logs = debug_logger.get_logs(component=component, level=level, limit=limit)
        
        # Get component list for filtering
        components = debug_logger.get_components()
        
        debug_logger.log_api_response('/api/debug/logs', 200, {
            "logs_count": len(logs),
            "component_filter": component,
            "level_filter": level
        })
        
        return jsonify({
            "logs": logs,
            "components": components,
            "filters": {
                "component": component,
                "level": level,
                "limit": limit
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        debug_logger.log_error("API", "Failed to get debug logs", e)
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/stop', methods=['POST'])
def stop_test_execution():
    """Stop current test execution"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/test/stop', 'POST')
    
    try:
        # Update execution state
        test_execution_state.update({
            "is_running": False,
            "status": "stopped",
            "current_phase": "Stopped by user"
        })
        
        debug_logger.log_info("TestExecution", "Test execution stopped by user")
        debug_logger.log_api_response('/api/test/stop', 200, {"status": "stopped"})
        
        return jsonify({
            "status": "stopped",
            "message": "Test execution stopped successfully"
        })
        
    except Exception as e:
        debug_logger.log_error("API", "Failed to stop test execution", e)
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/status', methods=['GET'])
def get_test_status():
    """Get current test execution status (alias for /api/test/logs for compatibility)"""
    debug_logger.log_api_request('/api/test/status', 'GET')
    
    try:
        # Return same data as test logs endpoint for compatibility
        live_logs = debug_logger.get_live_logs(50)
        
        # Get current execution state
        execution_state = {
            "isRunning": test_execution_state.get("is_running", False),
            "currentTest": test_execution_state.get("current_test"),
            "status": test_execution_state.get("status", "idle"),
            "progress": test_execution_state.get("progress", 0),
            "currentPhase": test_execution_state.get("current_phase", ""),
            "targetUrl": test_execution_state.get("target_url"),
            "websiteAnalysisComplete": test_execution_state.get("website_analysis_complete", False),
            "testGenerationComplete": test_execution_state.get("test_generation_complete", False),
            "testCasesGenerated": len(test_execution_state.get("generated_test_cases", []))
        }
        
        debug_logger.log_api_response('/api/test/status', 200, {
            "execution_status": execution_state["status"],
            "test_cases_count": execution_state["testCasesGenerated"]
        })
        
        return jsonify({
            "execution": execution_state,
            "logs": live_logs,
            "testSuite": test_execution_state.get("generated_test_suite"),
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        debug_logger.log_error("API", "Failed to get test status", e)
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/logs', methods=['GET'])
def get_test_logs():
    """Get live logs and execution status for real-time monitoring"""
    global test_execution_state
    
    debug_logger.log_api_request('/api/test/logs', 'GET')
    
    try:
        # Get live logs from debug logger
        live_logs = debug_logger.get_live_logs(50)
        
        # Get current execution state
        execution_state = {
            "isRunning": test_execution_state.get("is_running", False),
            "currentTest": test_execution_state.get("current_test"),
            "status": test_execution_state.get("status", "idle"),
            "progress": test_execution_state.get("progress", 0),
            "currentPhase": test_execution_state.get("current_phase", ""),
            "targetUrl": test_execution_state.get("target_url"),
            "websiteAnalysisComplete": test_execution_state.get("website_analysis_complete", False),
            "testGenerationComplete": test_execution_state.get("test_generation_complete", False),
            "testCasesGenerated": len(test_execution_state.get("generated_test_cases", []))
        }
        
        # Get Selenium execution state
        selenium_state = test_execution_state.get("selenium_execution_state", {})
        selenium_execution = {
            "isRunning": selenium_state.get("is_running", False),
            "currentTestIndex": selenium_state.get("current_test_index", 0),
            "totalTests": selenium_state.get("total_tests", 0),
            "passed": selenium_state.get("passed", 0),
            "failed": selenium_state.get("failed", 0),
            "errors": selenium_state.get("errors", 0),
            "currentTestName": selenium_state.get("current_test_name"),
            "testSteps": selenium_state.get("test_steps", []),
            "executionLogs": selenium_state.get("execution_logs", [])
        }
        
        debug_logger.log_api_response('/api/test/logs', 200, {
            "logs_count": len(live_logs),
            "execution_status": execution_state["status"]
        })
        
        return jsonify({
            "logs": live_logs,
            "execution": execution_state,
            "selenium": selenium_execution,
            "timestamp": datetime.now().isoformat(),
            # Legacy fields for compatibility
            "updates": test_execution_state["real_time_updates"],
            "generatedTestSuite": test_execution_state.get("generated_test_suite", None),
            "websiteAnalysis": test_execution_state.get("website_analysis", None),
            "seleniumExecution": test_execution_state.get("selenium_execution_state", {}),
            "generatedFiles": test_execution_state.get("selenium_execution_state", {}).get("generated_files", {}),
            "pdfReportPath": test_execution_state.get("selenium_execution_state", {}).get("pdf_report_path", None)
        })
        
    except Exception as e:
        debug_logger.log_error("API", "Failed to get test logs", e)
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/execute-selenium', methods=['POST'])
def execute_selenium_tests():
    """Execute generated test cases using Selenium"""
    global test_execution_state
    
    try:
        data = request.get_json()
        url = data.get('url')
        
        if not url:
            return jsonify({"error": "URL is required"}), 400
        
        if not REAL_SERVICES_AVAILABLE:
            return jsonify({"error": "Real services not available"}), 500
        
        # Check if we have generated test cases
        generated_tests = test_execution_state.get("generated_test_suite", {}).get("test_cases", [])
        if not generated_tests:
            return jsonify({"error": "No test cases available. Please run Dynamic Generator first."}), 400
        
        # Start Selenium execution in background
        def run_selenium_tests():
            try:
                test_execution_state["selenium_execution_state"]["is_running"] = True
                test_execution_state["selenium_execution_state"]["total_tests"] = len(generated_tests)
                
                # Execute tests with Selenium
                results = selenium_executor.execute_test_suite(generated_tests, url)
                
                # Update state with results
                test_execution_state["selenium_execution_state"].update({
                    "is_running": False,
                    "passed": results.get("passed", 0),
                    "failed": results.get("failed", 0),
                    "errors": results.get("errors", 0),
                    "execution_complete": True,
                    "suite_results": results
                })
                
                # Generate PDF report
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                reports_dir = "test_reports"
                os.makedirs(reports_dir, exist_ok=True)
                
                pdf_path = os.path.join(reports_dir, f"selenium_test_report_{timestamp}.pdf")
                pdf_generator.generate_report(results, pdf_path)
                test_execution_state["selenium_execution_state"]["pdf_report_path"] = pdf_path
                
                # Generate downloadable scripts
                scripts_dir = "downloadable_scripts"
                generated_files = pdf_generator.generate_downloadable_scripts(generated_tests, scripts_dir)
                test_execution_state["selenium_execution_state"]["generated_files"] = generated_files
                
            except Exception as e:
                test_execution_state["selenium_execution_state"].update({
                    "is_running": False,
                    "error": str(e),
                    "execution_complete": True
                })
        
        # Start execution thread
        execution_thread = threading.Thread(target=run_selenium_tests, daemon=True)
        execution_thread.start()
        
        return jsonify({
            "message": "Selenium test execution started",
            "totalTests": len(generated_tests)
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/selenium-status', methods=['GET'])
def get_selenium_status():
    """Get Selenium execution status"""
    return jsonify(test_execution_state.get("selenium_execution_state", {}))

@app.route('/api/test/download/<file_type>', methods=['GET'])
def download_test_file(file_type):
    """Download generated test files"""
    try:
        generated_files = test_execution_state.get("selenium_execution_state", {}).get("generated_files", {})
        
        if file_type not in generated_files:
            return jsonify({"error": f"File type {file_type} not available"}), 404
        
        file_path = generated_files[file_type]
        directory = os.path.dirname(file_path)
        filename = os.path.basename(file_path)
        
        return send_from_directory(directory, filename, as_attachment=True)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/test/download-pdf-report', methods=['GET'])
def download_pdf_report():
    """Download PDF test report"""
    try:
        pdf_path = test_execution_state.get("selenium_execution_state", {}).get("pdf_report_path")
        
        if not pdf_path or not os.path.exists(pdf_path):
            return jsonify({"error": "PDF report not available"}), 404
        
        directory = os.path.dirname(pdf_path)
        filename = os.path.basename(pdf_path)
        
        return send_from_directory(directory, filename, as_attachment=True)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Background thread to generate periodic updates
def generate_periodic_updates():
    """Generate periodic real-time updates"""
    while True:
        time.sleep(random.randint(10, 30))  # Random interval between 10-30 seconds
        
        if len(test_execution_state["real_time_updates"]) < 50:  # Limit updates
            update = generate_realtime_update()
            test_execution_state["real_time_updates"].append(update)
            
            # Keep only last 20 updates
            test_execution_state["real_time_updates"] = test_execution_state["real_time_updates"][-20:]

if __name__ == '__main__':
    print("🚀 Starting QA Agent Pro API Server...")
    print("📊 Dashboard API: http://localhost:5000/api/dashboard/summary")
    print("📋 Reports API: http://localhost:5000/api/reports/summary")
    print("🔧 Health Check: http://localhost:5000/api/health")
    print("🌐 Test a live website by using the Dynamic Generator!")
    
    # Start background update generator
    update_thread = threading.Thread(target=generate_periodic_updates, daemon=True)
    update_thread.start()
    
    app.run(debug=True, port=5000, host='0.0.0.0')
