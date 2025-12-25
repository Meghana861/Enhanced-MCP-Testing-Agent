"""
Real Test Case Generator with Playwright Integration
Generates actual test cases from live website analysis
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Any

# Import our analyzer
try:
    from .comprehensive_website_analyzer import ComprehensiveWebsiteAnalyzer
except ImportError:
    from comprehensive_website_analyzer import ComprehensiveWebsiteAnalyzer

class RealTestCaseGenerator:
    """
    Real test case generator that creates actual test cases from live website analysis
    """
    
    def __init__(self):
        self.analyzer = ComprehensiveWebsiteAnalyzer()
        self.test_storage_dir = "generated_test_cases"
        os.makedirs(self.test_storage_dir, exist_ok=True)
    
    async def analyze_and_generate_tests(self, url: str) -> Dict[str, Any]:
        """
        Main method to analyze website and generate test cases
        """
        print(f"🚀 Starting comprehensive analysis of: {url}")
        
        try:
            # Phase 1: Website Analysis using Playwright
            print("📊 Phase 1: Deep Website Analysis...")
            website_map = await self.analyzer.analyze_website(url, max_pages=5)
            
            # Phase 2: Test Case Generation
            print("🎯 Phase 2: Generating Test Cases...")
            test_suite = self._generate_test_suite_from_analysis(website_map)
            
            # Phase 3: Store test cases
            print("💾 Phase 3: Storing Test Cases...")
            self._store_test_cases(url, test_suite)
            
            return {
                'status': 'completed',
                'website_analysis': website_map,
                'test_suite': test_suite,
                'storage_location': self.test_storage_dir
            }
            
        except Exception as e:
            print(f"❌ Error in analysis and generation: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'partial_results': {}
            }
    
    def _generate_test_suite_from_analysis(self, website_map: Dict[str, Any]) -> Dict[str, Any]:
        """Generate test suite from website analysis"""
        
        test_suite = {
            'generation_timestamp': datetime.now().isoformat(),
            'base_url': website_map.get('base_url', ''),
            'analysis_summary': website_map.get('discovery_summary', {}),
            'test_cases': {
                'functional': [],
                'ui': [],
                'api': [],
                'security': [],
                'performance': []
            },
            'total_test_cases': 0,
            'execution_estimates': {}
        }
        
        # Generate functional tests from forms
        functional_tests = self._generate_form_tests(website_map.get('forms', []))
        test_suite['test_cases']['functional'] = functional_tests
        
        # Generate UI tests from interactive elements
        ui_tests = self._generate_ui_tests(website_map)
        test_suite['test_cases']['ui'] = ui_tests
        
        # Generate API tests from discovered endpoints
        api_tests = self._generate_api_tests(website_map.get('api_endpoints', []))
        test_suite['test_cases']['api'] = api_tests
        
        # Generate security tests
        security_tests = self._generate_security_tests(website_map)
        test_suite['test_cases']['security'] = security_tests
        
        # Generate performance tests
        performance_tests = self._generate_performance_tests(website_map)
        test_suite['test_cases']['performance'] = performance_tests
        
        # Calculate totals
        test_suite['total_test_cases'] = sum(len(tests) for tests in test_suite['test_cases'].values())
        
        return test_suite
    
    def _generate_form_tests(self, forms: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate functional tests for discovered forms"""
        functional_tests = []
        
        for i, form in enumerate(forms):
            # Positive test case
            functional_tests.append({
                'id': f"FUNC_FORM_{i+1}_POSITIVE",
                'title': f"Form Submission - Valid Data (Form {i+1})",
                'description': f"Test successful form submission with valid data",
                'type': 'functional',
                'priority': 'high',
                'steps': [
                    f"Navigate to form at index {i}",
                    "Fill all required fields with valid data",
                    "Submit the form",
                    "Verify successful submission"
                ],
                'expected_result': "Form submits successfully with confirmation",
                'test_data': self._generate_form_test_data(form, 'valid'),
                'form_details': {
                    'action': form.get('action', ''),
                    'method': form.get('method', 'GET'),
                    'field_count': len(form.get('fields', []))
                }
            })
            
            # Negative test case - empty fields
            if any(field.get('required', False) for field in form.get('fields', [])):
                functional_tests.append({
                    'id': f"FUNC_FORM_{i+1}_NEGATIVE_EMPTY",
                    'title': f"Form Submission - Empty Required Fields (Form {i+1})",
                    'description': f"Test form validation with empty required fields",
                    'type': 'functional',
                    'priority': 'high',
                    'steps': [
                        f"Navigate to form at index {i}",
                        "Leave required fields empty",
                        "Attempt to submit the form",
                        "Verify validation errors appear"
                    ],
                    'expected_result': "Form validation prevents submission and shows error messages",
                    'test_data': self._generate_form_test_data(form, 'empty'),
                    'form_details': {
                        'action': form.get('action', ''),
                        'method': form.get('method', 'GET'),
                        'field_count': len(form.get('fields', []))
                    }
                })
            
            # Boundary test case
            functional_tests.append({
                'id': f"FUNC_FORM_{i+1}_BOUNDARY",
                'title': f"Form Submission - Boundary Values (Form {i+1})",
                'description': f"Test form with boundary values (max length, special characters)",
                'type': 'functional',
                'priority': 'medium',
                'steps': [
                    f"Navigate to form at index {i}",
                    "Fill fields with boundary values (max length, special chars)",
                    "Submit the form",
                    "Verify form handles boundary values correctly"
                ],
                'expected_result': "Form processes boundary values appropriately",
                'test_data': self._generate_form_test_data(form, 'boundary'),
                'form_details': {
                    'action': form.get('action', ''),
                    'method': form.get('method', 'GET'),
                    'field_count': len(form.get('fields', []))
                }
            })
        
        return functional_tests
    
    def _generate_ui_tests(self, website_map: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate UI tests from page analysis"""
        ui_tests = []
        
        pages = website_map.get('pages', {})
        for url, page_data in pages.items():
            # Page load test
            ui_tests.append({
                'id': f"UI_PAGE_LOAD_{len(ui_tests)+1}",
                'title': f"Page Load Test - {page_data.get('title', 'Unknown')}",
                'description': f"Verify page loads correctly and displays all elements",
                'type': 'ui',
                'priority': 'high',
                'steps': [
                    f"Navigate to {url}",
                    "Wait for page to fully load",
                    "Verify page title is correct",
                    "Verify main elements are visible"
                ],
                'expected_result': f"Page loads successfully with title: {page_data.get('title', 'Unknown')}",
                'page_url': url
            })
            
            # Interactive elements test
            interactive_elements = page_data.get('interactive_elements', {})
            if interactive_elements:
                ui_tests.append({
                    'id': f"UI_INTERACTIVE_{len(ui_tests)+1}",
                    'title': f"Interactive Elements Test - {page_data.get('title', 'Unknown')}",
                    'description': f"Test all interactive elements are functional",
                    'type': 'ui',
                    'priority': 'medium',
                    'steps': [
                        f"Navigate to {url}",
                        "Locate all interactive elements",
                        "Test button clicks, dropdown selections",
                        "Verify elements respond correctly"
                    ],
                    'expected_result': "All interactive elements function properly",
                    'page_url': url,
                    'elements_count': sum(len(elements) for elements in interactive_elements.values())
                })
        
        return ui_tests
    
    def _generate_api_tests(self, api_endpoints: List[str]) -> List[Dict[str, Any]]:
        """Generate API tests from discovered endpoints"""
        api_tests = []
        
        for i, endpoint in enumerate(api_endpoints):
            # Basic API availability test
            api_tests.append({
                'id': f"API_AVAILABILITY_{i+1}",
                'title': f"API Endpoint Availability - {endpoint}",
                'description': f"Verify API endpoint is accessible and responds",
                'type': 'api',
                'priority': 'high',
                'steps': [
                    f"Send GET request to {endpoint}",
                    "Check response status code",
                    "Verify response format",
                    "Check response time"
                ],
                'expected_result': "API endpoint responds with valid status code",
                'endpoint': endpoint,
                'method': 'GET'
            })
            
            # API response validation test
            api_tests.append({
                'id': f"API_RESPONSE_{i+1}",
                'title': f"API Response Validation - {endpoint}",
                'description': f"Validate API response structure and data types",
                'type': 'api',
                'priority': 'medium',
                'steps': [
                    f"Send request to {endpoint}",
                    "Parse response JSON",
                    "Validate response schema",
                    "Check data types and required fields"
                ],
                'expected_result': "API response has valid structure and data types",
                'endpoint': endpoint,
                'method': 'GET'
            })
        
        return api_tests
    
    def _generate_security_tests(self, website_map: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate security tests"""
        security_tests = []
        
        forms = website_map.get('forms', [])
        
        # XSS tests for forms
        for i, form in enumerate(forms):
            security_tests.append({
                'id': f"SEC_XSS_FORM_{i+1}",
                'title': f"XSS Prevention Test - Form {i+1}",
                'description': f"Test form protection against XSS attacks",
                'type': 'security',
                'priority': 'high',
                'steps': [
                    f"Navigate to form at index {i}",
                    "Input XSS payloads in text fields",
                    "Submit the form",
                    "Verify XSS payloads are properly escaped"
                ],
                'expected_result': "Form properly escapes or rejects XSS payloads",
                'test_data': {
                    'xss_payloads': [
                        "<script>alert('XSS')</script>",
                        "javascript:alert('XSS')",
                        "<img src=x onerror=alert('XSS')>"
                    ]
                }
            })
        
        # SQL Injection tests
        for i, form in enumerate(forms):
            if any(field.get('type') == 'text' for field in form.get('fields', [])):
                security_tests.append({
                    'id': f"SEC_SQLi_FORM_{i+1}",
                    'title': f"SQL Injection Test - Form {i+1}",
                    'description': f"Test form protection against SQL injection",
                    'type': 'security',
                    'priority': 'high',
                    'steps': [
                        f"Navigate to form at index {i}",
                        "Input SQL injection payloads",
                        "Submit the form",
                        "Verify application doesn't expose database errors"
                    ],
                    'expected_result': "Form properly sanitizes SQL injection attempts",
                    'test_data': {
                        'sql_payloads': [
                            "' OR '1'='1",
                            "'; DROP TABLE users; --",
                            "' UNION SELECT * FROM users --"
                        ]
                    }
                })
        
        return security_tests
    
    def _generate_performance_tests(self, website_map: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate performance tests"""
        performance_tests = []
        
        pages = website_map.get('pages', {})
        
        for url, page_data in pages.items():
            # Page load performance test
            performance_tests.append({
                'id': f"PERF_LOAD_{len(performance_tests)+1}",
                'title': f"Page Load Performance - {page_data.get('title', 'Unknown')}",
                'description': f"Measure page load performance metrics",
                'type': 'performance',
                'priority': 'medium',
                'steps': [
                    f"Navigate to {url}",
                    "Measure time to first byte (TTFB)",
                    "Measure first contentful paint (FCP)",
                    "Measure largest contentful paint (LCP)",
                    "Measure cumulative layout shift (CLS)"
                ],
                'expected_result': "Page loads within acceptable performance thresholds",
                'page_url': url,
                'performance_thresholds': {
                    'ttfb': '< 200ms',
                    'fcp': '< 1.8s',
                    'lcp': '< 2.5s',
                    'cls': '< 0.1'
                }
            })
        
        return performance_tests
    
    def _generate_form_test_data(self, form: Dict[str, Any], data_type: str) -> Dict[str, Any]:
        """Generate test data for form fields"""
        test_data = {}
        
        for field in form.get('fields', []):
            field_name = field.get('name', '')
            field_type = field.get('type', 'text')
            
            if data_type == 'valid':
                if field_type == 'email':
                    test_data[field_name] = 'test@example.com'
                elif field_type == 'password':
                    test_data[field_name] = 'SecurePass123!'
                elif field_type == 'number':
                    test_data[field_name] = '123'
                elif field_type == 'tel':
                    test_data[field_name] = '+1234567890'
                else:
                    test_data[field_name] = 'Valid Test Data'
            
            elif data_type == 'empty':
                test_data[field_name] = ''
            
            elif data_type == 'boundary':
                if field_type == 'email':
                    test_data[field_name] = 'a' * 50 + '@example.com'
                elif field_type == 'number':
                    test_data[field_name] = '999999999'
                else:
                    max_length = field.get('max_length')
                    if max_length:
                        test_data[field_name] = 'X' * int(max_length)
                    else:
                        test_data[field_name] = 'X' * 255
        
        return test_data
    
    def _store_test_cases(self, url: str, test_suite: Dict[str, Any]):
        """Store generated test cases to files"""
        try:
            # Create filename from URL
            safe_url = url.replace('https://', '').replace('http://', '').replace('/', '_').replace(':', '_')
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"test_suite_{safe_url}_{timestamp}.json"
            
            filepath = os.path.join(self.test_storage_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(test_suite, f, indent=2, ensure_ascii=False)
            
            print(f"📁 Test cases stored in: {filepath}")
            
            # Also create a summary file
            summary_filename = f"summary_{safe_url}_{timestamp}.txt"
            summary_filepath = os.path.join(self.test_storage_dir, summary_filename)
            
            with open(summary_filepath, 'w', encoding='utf-8') as f:
                f.write(f"Test Suite Summary for {url}\n")
                f.write(f"Generated on: {test_suite['generation_timestamp']}\n")
                f.write(f"Total Test Cases: {test_suite['total_test_cases']}\n\n")
                
                for test_type, tests in test_suite['test_cases'].items():
                    f.write(f"{test_type.upper()} TESTS: {len(tests)}\n")
                    for test in tests:
                        f.write(f"  - {test['id']}: {test['title']}\n")
                    f.write("\n")
            
            print(f"📋 Test summary stored in: {summary_filepath}")
            
        except Exception as e:
            print(f"❌ Error storing test cases: {str(e)}")

# Create a global instance for the API to use
real_test_generator = RealTestCaseGenerator()
