"""
Generation Phase Demo
Demonstrates the TestCaseGeneratorAgent working with Website Map
"""

import asyncio
import json
from services.website_analyzer_agent import WebsiteAnalyzerAgent
from services.test_case_generator_agent import TestCaseGeneratorAgent

async def demo_generation_phase():
    """
    Demonstrate the Generation Phase:
    1. Website Analysis (Discovery Phase output)
    2. Test Case Generation with Dynamic Data
    """
    
    print("🚀 Starting Generation Phase Demo")
    print("=" * 50)
    
    # Step 1: Initialize agents
    website_analyzer = WebsiteAnalyzerAgent(max_pages=10, max_depth=2)
    test_generator = TestCaseGeneratorAgent()
    
    # Step 2: Simulate Website Analysis (Discovery Phase)
    print("\n📊 Phase 1: Website Discovery & Analysis")
    print("-" * 30)
    
    target_url = "https://example.com"  # Example URL
    
    # This would normally be done by the Discovery Phase
    mock_website_map = {
        'discovery_summary': {
            'total_pages': 5,
            'total_api_endpoints': 3,
            'total_forms': 2,
            'total_interactive_elements': 15,
            'total_dynamic_areas': 4,
            'total_security_findings': 1,
            'total_testable_areas': 8
        },
        'pages': {
            'https://example.com': {
                'title': 'Home Page',
                'forms': [],
                'interactive_elements': {'buttons': 3, 'links': 8},
                'performance_metrics': {'load_time': 2.1}
            },
            'https://example.com/login': {
                'title': 'Login Page',
                'forms': [
                    {
                        'form_index': 0,
                        'page_url': 'https://example.com/login',
                        'action': '/api/auth/login',
                        'method': 'POST',
                        'fields': [
                            {'name': 'email', 'type': 'email', 'required': True},
                            {'name': 'password', 'type': 'password', 'required': True}
                        ],
                        'submit_buttons': [
                            {'name': 'submit', 'type': 'submit', 'text': 'Login'}
                        ]
                    }
                ]
            }
        },
        'api_endpoints': [
            'https://example.com/api/auth/login',
            'https://example.com/api/users',
            'https://example.com/api/products'
        ],
        'forms': [
            {
                'form_index': 0,
                'page_url': 'https://example.com/login',
                'action': '/api/auth/login',
                'method': 'POST',
                'fields': [
                    {'name': 'email', 'type': 'email', 'required': True, 'placeholder': 'Enter email'},
                    {'name': 'password', 'type': 'password', 'required': True, 'placeholder': 'Enter password'}
                ],
                'submit_buttons': [{'name': 'submit', 'type': 'submit'}],
                'security_tokens': []
            },
            {
                'form_index': 1,
                'page_url': 'https://example.com/register',
                'action': '/api/auth/register',
                'method': 'POST',
                'fields': [
                    {'name': 'first_name', 'type': 'text', 'required': True},
                    {'name': 'last_name', 'type': 'text', 'required': True},
                    {'name': 'email', 'type': 'email', 'required': True},
                    {'name': 'password', 'type': 'password', 'required': True},
                    {'name': 'confirm_password', 'type': 'password', 'required': True},
                    {'name': 'age', 'type': 'number', 'min': '13', 'max': '120'}
                ]
            }
        ],
        'interactive_elements': {
            'buttons': [
                {'text': 'Login', 'type': 'submit', 'page_url': 'https://example.com/login'},
                {'text': 'Register', 'type': 'button', 'page_url': 'https://example.com'},
                {'text': 'Forgot Password', 'type': 'button', 'page_url': 'https://example.com/login'}
            ],
            'links': [
                {'text': 'Home', 'href': '/', 'page_url': 'https://example.com'},
                {'text': 'Products', 'href': '/products', 'page_url': 'https://example.com'},
                {'text': 'Contact', 'href': '/contact', 'page_url': 'https://example.com'}
            ]
        },
        'dynamic_content_areas': [
            {
                'type': 'ajax_container',
                'selector': '#product-list',
                'content_url': '/api/products',
                'page_url': 'https://example.com/products'
            }
        ],
        'security_findings': [
            {
                'type': 'missing_security_headers',
                'url': 'https://example.com',
                'missing_headers': ['X-Frame-Options'],
                'severity': 'medium'
            }
        ],
        'testable_areas': [
            {
                'type': 'form_testing',
                'priority': 'high',
                'area': 'Login Form',
                'description': 'Test login functionality with 2 fields',
                'test_types': ['functional', 'validation', 'security']
            },
            {
                'type': 'api_testing',
                'priority': 'high',
                'area': 'Authentication API',
                'description': 'Test API endpoints for authentication',
                'test_types': ['api', 'security', 'performance']
            }
        ]
    }
    
    print(f"✅ Website Map Created:")
    print(f"   📄 Pages discovered: {mock_website_map['discovery_summary']['total_pages']}")
    print(f"   🔗 API endpoints: {mock_website_map['discovery_summary']['total_api_endpoints']}")
    print(f"   📝 Forms found: {mock_website_map['discovery_summary']['total_forms']}")
    print(f"   🎯 Interactive elements: {mock_website_map['discovery_summary']['total_interactive_elements']}")
    print(f"   🧪 Testable areas: {mock_website_map['discovery_summary']['total_testable_areas']}")
    
    # Step 3: Test Case Generation Phase
    print("\n🧪 Phase 2: Test Case Generation")
    print("-" * 30)
    
    generation_config = {
        'generate_functional_tests': True,
        'generate_ui_tests': True,
        'generate_api_tests': True,
        'generate_security_tests': True,
        'generate_performance_tests': True,
        'generate_accessibility_tests': True,
        'include_negative_tests': True,
        'include_boundary_tests': True,
        'generate_test_data': True
    }
    
    print("🔄 Generating comprehensive test suite...")
    test_suite = await test_generator.generate_comprehensive_test_suite(
        website_map=mock_website_map,
        generation_config=generation_config
    )
    
    # Step 4: Display Results
    print("\n📊 Test Generation Results")
    print("=" * 40)
    
    total_tests = 0
    for test_type, test_cases in test_suite.get('test_cases', {}).items():
        count = len(test_cases)
        total_tests += count
        print(f"   {test_type.upper()}: {count} test cases")
        
        # Show sample test case
        if test_cases and count > 0:
            sample = test_cases[0]
            print(f"      Sample: {sample.title}")
            print(f"      Priority: {sample.priority.value}")
            print(f"      Complexity: {sample.complexity.value}")
            print(f"      Test Data: {len(sample.test_data)} data points")
    
    print(f"\n📈 Summary:")
    print(f"   Total Test Cases Generated: {total_tests}")
    print(f"   Estimated Duration: {test_suite.get('execution_plan', {}).get('estimated_duration', 0)} minutes")
    
    # Step 5: Show Test Data Generation
    print("\n📊 Dynamic Test Data Generation")
    print("-" * 35)
    
    test_data_sets = test_suite.get('test_data_sets', {})
    for data_type, data_content in test_data_sets.items():
        print(f"   {data_type.upper()}:")
        if isinstance(data_content, dict):
            for key, value in data_content.items():
                if isinstance(value, dict):
                    print(f"      {key}: {len(value)} data sets")
                elif isinstance(value, list):
                    print(f"      {key}: {len(value)} items")
        elif isinstance(data_content, list):
            print(f"      {len(data_content)} items")
    
    # Step 6: Show Coverage Analysis
    print("\n📊 Coverage Analysis")
    print("-" * 20)
    
    coverage = test_suite.get('coverage_analysis', {})
    print(f"   Functional Coverage: {coverage.get('functional_coverage', 0):.1f}%")
    print(f"   API Coverage: {coverage.get('api_coverage', 0):.1f}%")
    print(f"   UI Coverage: {coverage.get('ui_coverage', 0):.1f}%")
    
    gaps = coverage.get('coverage_gaps', [])
    if gaps:
        print(f"\n⚠️  Coverage Gaps:")
        for gap in gaps:
            print(f"      - {gap}")
    
    # Step 7: Show Recommendations
    print("\n💡 Test Recommendations")
    print("-" * 25)
    
    recommendations = test_suite.get('recommendations', [])
    for i, rec in enumerate(recommendations[:5], 1):  # Show first 5
        print(f"   {i}. {rec}")
    
    print(f"\n✅ Generation Phase Complete!")
    print(f"🎯 Ready for Test Execution Phase")
    
    return test_suite

async def show_detailed_test_case():
    """Show a detailed test case example"""
    print("\n" + "="*60)
    print("📋 DETAILED TEST CASE EXAMPLE")
    print("="*60)
    
    test_generator = TestCaseGeneratorAgent()
    
    # Sample form for demonstration
    sample_form = {
        'form_index': 0,
        'page_url': 'https://example.com/login',
        'action': '/api/auth/login',
        'method': 'POST',
        'fields': [
            {'name': 'email', 'type': 'email', 'required': True},
            {'name': 'password', 'type': 'password', 'required': True}
        ]
    }
    
    # Generate test cases for this form
    form_tests = test_generator._generate_form_functional_tests(sample_form)
    
    if form_tests:
        test_case = form_tests[0]  # Get first test case
        
        print(f"🆔 Test ID: {test_case.id}")
        print(f"📝 Title: {test_case.title}")
        print(f"📋 Description: {test_case.description}")
        print(f"🏷️  Type: {test_case.test_type.value}")
        print(f"⭐ Priority: {test_case.priority.value}")
        print(f"🔧 Complexity: {test_case.complexity.value}")
        
        print(f"\n📋 Preconditions:")
        for i, precondition in enumerate(test_case.preconditions, 1):
            print(f"   {i}. {precondition}")
        
        print(f"\n🔄 Test Steps:")
        for step in test_case.test_steps:
            print(f"   Step {step['step']}: {step['action']}")
            if 'data' in step:
                print(f"        Data: {step['data']}")
        
        print(f"\n✅ Expected Results:")
        for i, result in enumerate(test_case.expected_results, 1):
            print(f"   {i}. {result}")
        
        print(f"\n📊 Test Data:")
        for key, value in test_case.test_data.items():
            print(f"   {key}: {value}")
        
        print(f"\n🏷️  Tags: {', '.join(test_case.tags)}")
        print(f"⏱️  Estimated Duration: {test_case.estimated_duration} minutes")
        print(f"🤖 Automation Feasibility: {test_case.automation_feasibility}")

if __name__ == "__main__":
    print("🔬 QA Agent Pro - Generation Phase Demo")
    print("=" * 50)
    
    # Run the demo
    asyncio.run(demo_generation_phase())
    
    # Show detailed test case
    asyncio.run(show_detailed_test_case())
