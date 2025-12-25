"""
Analysis Phase Demo
Demonstrates the complete Analysis Phase with AI-powered root cause analysis,
business reporting, and self-healing recommendations
"""

import asyncio
import json
from datetime import datetime, timedelta
from services.test_executor_agent import TestExecutorAgent, TestExecutionResult, TestStatus, FailureType
from services.report_analyzer_agent import ReportAnalyzerAgent, BusinessImpact
from services.test_case_generator_agent import TestType, TestPriority, TestComplexity

async def demo_analysis_phase():
    """
    Demonstrate the Analysis Phase:
    1. Test Execution with comprehensive data collection
    2. AI-powered Root Cause Analysis
    3. Business Summary Generation
    4. Technical Report Creation
    5. Self-Healing Recommendations
    """
    
    print("🔬 Starting Analysis Phase Demo")
    print("=" * 50)
    
    # Step 1: Initialize Analysis Agents
    test_executor = TestExecutorAgent()
    report_analyzer = ReportAnalyzerAgent({
        # AI configuration (optional - will use rule-based analysis if not available)
        'openai_api_key': None,  # Add your API key here for AI analysis
        'anthropic_api_key': None  # Add your API key here for AI analysis
    })
    
    # Step 2: Simulate Test Execution Results with Real Failure Data
    print("\n📊 Phase 1: Test Execution Results Collection")
    print("-" * 45)
    
    # Create mock execution results that simulate real test failures
    mock_execution_results = create_mock_execution_results()
    
    print(f"✅ Execution Results Collected:")
    print(f"   📈 Total Tests: {len(mock_execution_results['test_results'])}")
    print(f"   ✅ Passed: {len([r for r in mock_execution_results['test_results'] if r.status == TestStatus.PASSED])}")
    print(f"   ❌ Failed: {len([r for r in mock_execution_results['test_results'] if r.status == TestStatus.FAILED])}")
    print(f"   📸 Screenshots: {sum(len(r.screenshots) for r in mock_execution_results['test_results'])}")
    print(f"   📝 Log Entries: {sum(len(r.logs) for r in mock_execution_results['test_results'])}")
    print(f"   🔧 Performance Metrics: {len([r for r in mock_execution_results['test_results'] if r.performance_metrics])}")
    
    # Step 3: AI-Powered Root Cause Analysis
    print("\n🧠 Phase 2: AI-Powered Root Cause Analysis")
    print("-" * 42)
    
    print("🔄 Analyzing failed tests for root causes...")
    analysis_results = await report_analyzer.analyze_execution_results(
        execution_results=mock_execution_results,
        analysis_config={
            'perform_root_cause_analysis': True,
            'generate_business_summary': True,
            'generate_technical_report': True,
            'identify_self_healing': True,
            'perform_trend_analysis': True,
            'use_ai_analysis': True,  # Will fall back to rule-based if AI not available
            'assess_business_impact': True
        }
    )
    
    # Step 4: Display Root Cause Analysis Results
    print("\n📊 Root Cause Analysis Results")
    print("=" * 35)
    
    root_cause_analyses = analysis_results.get('root_cause_analyses', [])
    for i, analysis in enumerate(root_cause_analyses, 1):
        print(f"\n🔍 Failure Analysis #{i}")
        print(f"   Test: {analysis.test_name}")
        print(f"   Root Cause: {analysis.root_cause}")
        print(f"   Confidence: {analysis.confidence_score:.2f}")
        print(f"   Business Impact: {analysis.business_impact.value}")
        print(f"   Self-Healing Potential: {analysis.self_healing_potential}")
        
        print(f"   Contributing Factors:")
        for factor in analysis.contributing_factors[:3]:  # Show first 3
            print(f"      • {factor}")
        
        print(f"   Recommended Actions:")
        for action in analysis.recommended_actions[:2]:  # Show first 2
            print(f"      ➤ {action}")
    
    # Step 5: Business Summary
    print("\n💼 Phase 3: Business-Focused Summary")
    print("-" * 35)
    
    business_summary = analysis_results.get('business_summary', {})
    if business_summary:
        print(f"📅 Execution Date: {business_summary.get('execution_date', 'N/A')}")
        print(f"📊 Test Coverage: {business_summary.get('total_tests', 0)} tests executed")
        print(f"✅ Pass Rate: {business_summary.get('pass_rate', 0):.1f}%")
        print(f"🚨 Critical Failures: {business_summary.get('critical_failures', 0)}")
        print(f"📈 Quality Score: {business_summary.get('quality_score', 0):.1f}/100")
        
        print(f"\n🎯 Affected Features:")
        for feature in business_summary.get('affected_features', [])[:5]:
            print(f"      • {feature}")
        
        print(f"\n💡 Business Recommendations:")
        for rec in business_summary.get('recommendations', [])[:3]:
            print(f"      ➤ {rec}")
        
        print(f"\n🔥 Next Actions:")
        for action in business_summary.get('next_actions', [])[:3]:
            print(f"      🎯 {action}")
        
        # Business Risk Assessment
        business_risks = business_summary.get('business_risks', [])
        if business_risks:
            print(f"\n⚠️  Business Risks Identified:")
            for risk in business_risks[:3]:
                risk_level = risk.get('level', 'Unknown')
                risk_desc = risk.get('description', 'No description')
                print(f"      🔴 {risk_level}: {risk_desc}")
    
    # Step 6: Technical Report Highlights
    print("\n🔧 Phase 4: Technical Report Highlights")
    print("-" * 38)
    
    technical_report = analysis_results.get('technical_report', {})
    if technical_report:
        exec_summary = technical_report.get('execution_summary', {})
        failure_analysis = technical_report.get('failure_analysis', {})
        perf_analysis = technical_report.get('performance_analysis', {})
        
        print(f"⚡ Execution Summary:")
        print(f"   Duration: {exec_summary.get('total_duration', 0):.2f} seconds")
        print(f"   Average Test Time: {exec_summary.get('avg_test_duration', 0):.2f}s")
        print(f"   Environment: {exec_summary.get('environment', 'Unknown')}")
        
        print(f"\n📊 Failure Breakdown:")
        failure_types = failure_analysis.get('failure_types_distribution', {})
        for failure_type, count in failure_types.items():
            print(f"   {failure_type}: {count} occurrences")
        
        print(f"\n⚡ Performance Analysis:")
        slow_tests = perf_analysis.get('slow_tests', [])
        if slow_tests:
            print(f"   Slowest test: {slow_tests[0].get('duration', 0):.2f}s")
            print(f"   Performance issues: {len(slow_tests)} tests")
    
    # Step 7: Self-Healing Recommendations
    print("\n🔧 Phase 5: Self-Healing Opportunities")
    print("-" * 38)
    
    self_healing = analysis_results.get('self_healing_recommendations', [])
    for i, opportunity in enumerate(self_healing[:3], 1):  # Show first 3
        print(f"\n🛠️  Self-Healing Opportunity #{i}")
        print(f"   Type: {opportunity.get('type', 'Unknown')}")
        print(f"   Test: {opportunity.get('test_id', 'Unknown')}")
        print(f"   Description: {opportunity.get('description', 'No description')}")
        
        implementation = opportunity.get('implementation', {})
        if implementation:
            print(f"   Strategy: {implementation.get('strategy', 'N/A')}")
            print(f"   Confidence: {implementation.get('confidence', 0):.2f}")
        
        print(f"   Business Value: {opportunity.get('business_value', 'Unknown')}")
        print(f"   Effort: {opportunity.get('effort_estimate', 'Unknown')}")
    
    # Step 8: Quality Metrics and Trends
    print("\n📈 Phase 6: Quality Metrics & Insights")
    print("-" * 35)
    
    quality_metrics = analysis_results.get('quality_metrics', {})
    trend_analysis = analysis_results.get('trend_analysis', {})
    
    print(f"📊 Quality Metrics:")
    print(f"   Reliability Score: {quality_metrics.get('reliability_score', 0):.1f}%")
    print(f"   Performance Score: {quality_metrics.get('performance_score', 0):.1f}%")
    print(f"   Security Score: {quality_metrics.get('security_score', 0):.1f}%")
    print(f"   Maintainability Score: {quality_metrics.get('maintainability_score', 0):.1f}%")
    
    if trend_analysis:
        print(f"\n📈 Trend Analysis:")
        print(f"   Failure Rate Trend: {trend_analysis.get('failure_rate_trend', 'Stable')}")
        print(f"   Performance Trend: {trend_analysis.get('performance_trend', 'Stable')}")
        print(f"   Most Common Issues: {', '.join(trend_analysis.get('common_issues', [])[:3])}")
    
    # Step 9: Actionable Insights
    print("\n💡 Phase 7: Actionable Insights")
    print("-" * 30)
    
    insights = analysis_results.get('actionable_insights', [])
    for i, insight in enumerate(insights[:5], 1):
        print(f"   {i}. {insight}")
    
    print(f"\n✅ Analysis Phase Complete!")
    print(f"📊 Generated comprehensive analysis with:")
    print(f"   🧠 {len(root_cause_analyses)} root cause analyses")
    print(f"   🛠️  {len(self_healing)} self-healing opportunities")
    print(f"   💼 Business-focused summary and recommendations")
    print(f"   🔧 Detailed technical report")
    print(f"   📈 Quality metrics and trend analysis")
    
    return analysis_results

def create_mock_execution_results():
    """Create realistic mock execution results with various failure types"""
    
    # Create realistic test execution results
    test_results = [
        # Successful test
        TestExecutionResult(
            test_id="login_functional_001",
            test_title="User Login with Valid Credentials",
            test_type="functional",
            status=TestStatus.PASSED,
            start_time=datetime.now() - timedelta(minutes=5),
            end_time=datetime.now() - timedelta(minutes=4, seconds=45),
            duration=15.0,
            passed=True,
            failed=False,
            error_message=None,
            failure_type=None,
            stack_trace=None,
            screenshots=[],
            logs=[{"level": "INFO", "message": "Test completed successfully"}],
            performance_metrics={"page_load_time": 2.1, "response_time": 0.8},
            network_requests=[],
            console_errors=[],
            test_data_used={"email": "test@example.com", "password": "password123"},
            assertions_made=[{"assertion": "login_successful", "result": "passed"}],
            steps_executed=[{"step": 1, "action": "Navigate to login page"}],
            browser_info={"browser_name": "chrome", "version": "118.0"},
            environment={"os": "Windows", "python_version": "3.9.0"},
            business_impact="Core user functionality",
            affected_features=["authentication"],
            retry_count=0,
            tags=["login", "functional", "critical"],
            dependencies=[]
        ),
        
        # Failed test - Element not found
        TestExecutionResult(
            test_id="checkout_functional_002",
            test_title="Checkout Process with Payment",
            test_type="functional",
            status=TestStatus.FAILED,
            start_time=datetime.now() - timedelta(minutes=3),
            end_time=datetime.now() - timedelta(minutes=2, seconds=30),
            duration=30.0,
            passed=False,
            failed=True,
            error_message="NoSuchElementException: Unable to locate element: #payment-submit-btn",
            failure_type=FailureType.ELEMENT_NOT_FOUND,
            stack_trace="selenium.common.exceptions.NoSuchElementException: Message: no such element: Unable to locate element...",
            screenshots=[{
                "name": "checkout_failure",
                "path": "/screenshots/checkout_002.png",
                "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
                "timestamp": datetime.now().isoformat()
            }],
            logs=[
                {"level": "ERROR", "message": "Element not found: #payment-submit-btn"},
                {"level": "INFO", "message": "Attempting element location with backup selectors"}
            ],
            performance_metrics={"page_load_time": 8.5, "response_time": 2.3},
            network_requests=[{"url": "/api/payment", "status": 200, "duration": 1.2}],
            console_errors=["TypeError: Cannot read property 'submit' of null"],
            test_data_used={"product_id": "12345", "quantity": 2, "payment_method": "credit_card"},
            assertions_made=[{"assertion": "payment_form_visible", "result": "failed"}],
            steps_executed=[
                {"step": 1, "action": "Add item to cart"},
                {"step": 2, "action": "Navigate to checkout"},
                {"step": 3, "action": "Fill payment form", "status": "failed"}
            ],
            browser_info={"browser_name": "chrome", "version": "118.0"},
            environment={"os": "Windows", "python_version": "3.9.0"},
            business_impact="Revenue-critical functionality",
            affected_features=["checkout", "payment", "e-commerce"],
            retry_count=1,
            tags=["checkout", "payment", "critical", "e-commerce"],
            dependencies=["login_functional_001"]
        ),
        
        # Failed test - Timeout
        TestExecutionResult(
            test_id="search_performance_003",
            test_title="Product Search Performance Test",
            test_type="performance",
            status=TestStatus.FAILED,
            start_time=datetime.now() - timedelta(minutes=2),
            end_time=datetime.now() - timedelta(minutes=1),
            duration=60.0,
            passed=False,
            failed=True,
            error_message="TimeoutException: Page load timeout after 30 seconds",
            failure_type=FailureType.TIMEOUT,
            stack_trace="selenium.common.exceptions.TimeoutException: Message: timeout: Timed out after 30 seconds...",
            screenshots=[{
                "name": "search_timeout",
                "path": "/screenshots/search_003.png",
                "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
                "timestamp": datetime.now().isoformat()
            }],
            logs=[
                {"level": "WARNING", "message": "Search taking longer than expected"},
                {"level": "ERROR", "message": "Timeout waiting for search results"}
            ],
            performance_metrics={"page_load_time": 30.0, "response_time": 15.2, "search_time": 25.3},
            network_requests=[
                {"url": "/api/search", "status": 200, "duration": 14.8},
                {"url": "/api/products", "status": 500, "duration": 30.0}
            ],
            console_errors=["500 Internal Server Error", "Failed to load resource: the server responded with a status of 500"],
            test_data_used={"search_query": "laptop", "filters": {"category": "electronics"}},
            assertions_made=[{"assertion": "search_results_loaded", "result": "timeout"}],
            steps_executed=[
                {"step": 1, "action": "Navigate to search page"},
                {"step": 2, "action": "Enter search query"},
                {"step": 3, "action": "Wait for results", "status": "timeout"}
            ],
            browser_info={"browser_name": "chrome", "version": "118.0"},
            environment={"os": "Windows", "python_version": "3.9.0"},
            business_impact="User experience degradation",
            affected_features=["search", "product_discovery", "performance"],
            retry_count=2,
            tags=["search", "performance", "timeout"],
            dependencies=[]
        ),
        
        # Failed test - Security issue
        TestExecutionResult(
            test_id="security_xss_004",
            test_title="XSS Protection in User Comments",
            test_type="security",
            status=TestStatus.FAILED,
            start_time=datetime.now() - timedelta(minutes=1),
            end_time=datetime.now() - timedelta(seconds=30),
            duration=30.0,
            passed=False,
            failed=True,
            error_message="SecurityViolation: XSS script executed successfully - security vulnerability detected",
            failure_type=FailureType.SECURITY_VIOLATION,
            stack_trace="SecurityException: XSS payload was not properly sanitized...",
            screenshots=[{
                "name": "xss_vulnerability",
                "path": "/screenshots/security_004.png",
                "base64": "iVBORw0KGgoAAAANSUhEUgAA...",
                "timestamp": datetime.now().isoformat()
            }],
            logs=[
                {"level": "CRITICAL", "message": "XSS payload executed"},
                {"level": "ERROR", "message": "Input sanitization failure"}
            ],
            performance_metrics={"page_load_time": 1.8, "response_time": 0.5},
            network_requests=[{"url": "/api/comments", "status": 200, "duration": 0.4}],
            console_errors=["XSS Alert triggered", "Unsafe script execution detected"],
            test_data_used={"comment": "<script>alert('XSS')</script>", "user_id": "test_user"},
            assertions_made=[{"assertion": "xss_blocked", "result": "failed"}],
            steps_executed=[
                {"step": 1, "action": "Submit comment with XSS payload"},
                {"step": 2, "action": "Verify script execution blocked", "status": "failed"}
            ],
            browser_info={"browser_name": "chrome", "version": "118.0"},
            environment={"os": "Windows", "python_version": "3.9.0"},
            business_impact="Critical security vulnerability",
            affected_features=["comments", "user_input", "security"],
            retry_count=0,
            tags=["security", "xss", "critical", "vulnerability"],
            dependencies=[]
        )
    ]
    
    # Create execution results structure
    execution_results = {
        'session_id': 'demo_session_12345',
        'execution_started': (datetime.now() - timedelta(minutes=5)).isoformat(),
        'execution_completed': datetime.now().isoformat(),
        'execution_config': {
            'parallel_execution': False,
            'capture_screenshots': True,
            'capture_logs': True,
            'capture_performance': True
        },
        'test_results': test_results,
        'execution_summary': {
            'total_tests': len(test_results),
            'passed_tests': len([r for r in test_results if r.status == TestStatus.PASSED]),
            'failed_tests': len([r for r in test_results if r.status == TestStatus.FAILED]),
            'pass_rate': 25.0,  # 1 out of 4 tests passed
            'total_duration': 135.0,
            'avg_test_duration': 33.75
        },
        'artifacts': {
            'screenshots': ['checkout_002.png', 'search_003.png', 'security_004.png'],
            'logs': ['session_12345.log'],
            'performance_data': {'overall_metrics': 'collected'},
            'network_traces': ['network_trace.json']
        },
        'analysis_data': {
            'failure_patterns': ['element_locator_failures', 'performance_timeouts', 'security_issues'],
            'performance_trends': {'declining': True},
            'error_distribution': {
                'element_not_found': 1,
                'timeout': 1,
                'security_violation': 1
            }
        }
    }
    
    return execution_results

if __name__ == "__main__":
    print("🔬 QA Agent Pro - Analysis Phase Demo")
    print("=" * 50)
    
    # Run the comprehensive analysis demo
    asyncio.run(demo_analysis_phase())
