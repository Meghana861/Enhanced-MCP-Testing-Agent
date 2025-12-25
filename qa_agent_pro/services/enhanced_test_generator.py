"""
Enhanced Test Case Generator using both Playwright and Selenium
Generates maximum test cases from website analysis with comprehensive logging
"""
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin, urlparse
import logging

# Selenium imports
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Playwright imports
from playwright.async_api import async_playwright, Page

# Local imports
from .comprehensive_website_analyzer import ComprehensiveWebsiteAnalyzer

class EnhancedTestGenerator:
    """
    Enhanced test case generator combining Playwright and Selenium
    Generates comprehensive test cases with detailed logging
    """
    
    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger("enhanced_test_generator")
        self.playwright_analyzer = ComprehensiveWebsiteAnalyzer()
        self.selenium_driver = None
        self.test_cases = []
        self.analysis_data = {}
        
    async def generate_comprehensive_tests(self, url: str, max_test_cases: int = 20) -> Dict[str, Any]:
        """
        Generate comprehensive test cases using both Playwright and Selenium
        
        Args:
            url: Website URL to analyze
            max_test_cases: Maximum number of test cases to generate
            
        Returns:
            Complete test suite with detailed test cases
        """
        start_time = time.time()
        self.logger.info(f"🚀 Starting comprehensive test generation for {url}")
        
        try:
            # Phase 1: Playwright Deep Analysis
            self.logger.info("📊 Phase 1: Running Playwright deep website analysis...")
            playwright_results = await self._run_playwright_analysis(url)
            
            # Phase 2: Selenium Additional Discovery
            self.logger.info("🔍 Phase 2: Running Selenium additional element discovery...")
            selenium_results = await self._run_selenium_analysis(url)
            
            # Phase 3: Combine Results and Generate Test Cases
            self.logger.info("🧩 Phase 3: Combining analysis results...")
            combined_analysis = self._combine_analysis_results(playwright_results, selenium_results)
            
            # Phase 4: Generate Enhanced Test Cases
            self.logger.info("📝 Phase 4: Generating enhanced test cases...")
            test_cases = self._generate_enhanced_test_cases(combined_analysis, max_test_cases)
            
            # Phase 5: Add Performance and Accessibility Tests
            self.logger.info("⚡ Phase 5: Adding performance and accessibility tests...")
            test_cases.extend(self._generate_performance_tests(url))
            test_cases.extend(self._generate_accessibility_tests(url))
            
            # Phase 6: Add Security and API Tests
            self.logger.info("🔒 Phase 6: Adding security and API tests...")
            test_cases.extend(self._generate_security_tests(combined_analysis))
            test_cases.extend(self._generate_api_tests(combined_analysis))
            
            generation_time = time.time() - start_time
            self.logger.info(f"✅ Test generation complete! Generated {len(test_cases)} test cases in {generation_time:.2f} seconds")
            
            return {
                'url': url,
                'generation_timestamp': datetime.now().isoformat(),
                'total_test_cases': len(test_cases),
                'test_cases': test_cases[:max_test_cases],
                'analysis_data': combined_analysis,
                'generation_time': generation_time,
                'tools_used': ['Playwright', 'Selenium'],
                'coverage_areas': [
                    'Functional Testing',
                    'UI Testing', 
                    'Performance Testing',
                    'Accessibility Testing',
                    'Security Testing',
                    'API Testing',
                    'Cross-browser Testing',
                    'Mobile Responsiveness'
                ]
            }
            
        except Exception as e:
            self.logger.error(f"❌ Error in comprehensive test generation: {str(e)}")
            raise
        finally:
            # Cleanup
            if self.selenium_driver:
                self.selenium_driver.quit()
                self.logger.info("🧹 Selenium driver cleaned up")
    
    async def _run_playwright_analysis(self, url: str) -> Dict[str, Any]:
        """Run comprehensive Playwright analysis"""
        self.logger.info(f"🎭 Starting Playwright analysis of {url}")
        
        try:
            # Use our existing comprehensive analyzer
            results = await self.playwright_analyzer.analyze_website(url, max_pages=5)
            
            self.logger.info(f"📄 Playwright found {len(results.get('pages', {}))} pages")
            self.logger.info(f"📝 Playwright found {len(results.get('forms', []))} forms")
            self.logger.info(f"🔗 Playwright found {len(results.get('api_endpoints', []))} API endpoints")
            
            return results
            
        except Exception as e:
            self.logger.error(f"❌ Playwright analysis failed: {str(e)}")
            return {}
    
    async def _run_selenium_analysis(self, url: str) -> Dict[str, Any]:
        """Run additional Selenium analysis for elements Playwright might miss"""
        self.logger.info(f"🕷️ Starting Selenium analysis of {url}")
        
        try:
            # Setup Selenium WebDriver
            chrome_options = ChromeOptions()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--window-size=1920,1080")
            
            self.selenium_driver = webdriver.Chrome(options=chrome_options)
            self.selenium_driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.selenium_driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            selenium_results = {
                'url': url,
                'title': self.selenium_driver.title,
                'additional_elements': {},
                'javascript_interactions': [],
                'shadow_dom_elements': [],
                'iframe_elements': [],
                'ajax_endpoints': [],
                'form_validations': []
            }
            
            # Discover additional interactive elements
            self.logger.info("🔍 Discovering additional interactive elements with Selenium...")
            selenium_results['additional_elements'] = self._discover_selenium_elements()
            
            # Check for JavaScript interactions
            self.logger.info("⚙️ Analyzing JavaScript interactions...")
            selenium_results['javascript_interactions'] = self._analyze_js_interactions()
            
            # Check for Shadow DOM elements
            self.logger.info("🌑 Checking for Shadow DOM elements...")
            selenium_results['shadow_dom_elements'] = self._check_shadow_dom()
            
            # Check for iframes
            self.logger.info("🖼️ Analyzing iframe elements...")
            selenium_results['iframe_elements'] = self._analyze_iframes()
            
            # Check for form validations
            self.logger.info("✅ Analyzing form validations...")
            selenium_results['form_validations'] = self._analyze_form_validations()
            
            self.logger.info(f"🕷️ Selenium analysis complete for {url}")
            return selenium_results
            
        except Exception as e:
            self.logger.error(f"❌ Selenium analysis failed: {str(e)}")
            return {}
        finally:
            # Keep driver alive for potential reuse, will cleanup in main method
            pass
    
    def _discover_selenium_elements(self) -> Dict[str, List[Dict[str, Any]]]:
        """Discover additional elements using Selenium's advanced selectors"""
        elements = {
            'clickable_elements': [],
            'input_elements': [],
            'media_elements': [],
            'table_elements': [],
            'list_elements': []
        }
        
        try:
            # Find clickable elements (beyond basic buttons)
            clickable = self.selenium_driver.find_elements(By.CSS_SELECTOR, 
                "[onclick], [role='button'], .btn, .button, [data-toggle], [data-click]")
            for elem in clickable[:10]:  # Limit to first 10
                try:
                    elements['clickable_elements'].append({
                        'tag': elem.tag_name,
                        'text': elem.text[:50],  # First 50 chars
                        'class': elem.get_attribute('class'),
                        'id': elem.get_attribute('id')
                    })
                except:
                    continue
            
            # Find advanced input elements
            inputs = self.selenium_driver.find_elements(By.CSS_SELECTOR,
                "input[type='range'], input[type='color'], input[type='date'], input[type='time']")
            for elem in inputs:
                try:
                    elements['input_elements'].append({
                        'type': elem.get_attribute('type'),
                        'name': elem.get_attribute('name'),
                        'id': elem.get_attribute('id')
                    })
                except:
                    continue
            
            # Find media elements
            media = self.selenium_driver.find_elements(By.CSS_SELECTOR, "video, audio, canvas, svg")
            for elem in media:
                try:
                    elements['media_elements'].append({
                        'tag': elem.tag_name,
                        'src': elem.get_attribute('src'),
                        'id': elem.get_attribute('id')
                    })
                except:
                    continue
            
            # Find table elements
            tables = self.selenium_driver.find_elements(By.TAG_NAME, "table")
            for table in tables[:5]:  # First 5 tables
                try:
                    rows = len(table.find_elements(By.TAG_NAME, "tr"))
                    cols = len(table.find_elements(By.TAG_NAME, "th")) or len(table.find_elements(By.TAG_NAME, "td"))
                    elements['table_elements'].append({
                        'rows': rows,
                        'columns': cols,
                        'id': table.get_attribute('id'),
                        'class': table.get_attribute('class')
                    })
                except:
                    continue
            
        except Exception as e:
            self.logger.warning(f"Error discovering Selenium elements: {str(e)}")
        
        return elements
    
    def _analyze_js_interactions(self) -> List[Dict[str, Any]]:
        """Analyze JavaScript interactions and event handlers"""
        interactions = []
        
        try:
            # Check for elements with JavaScript event handlers
            js_elements = self.selenium_driver.find_elements(By.CSS_SELECTOR,
                "[onload], [onchange], [onsubmit], [onmouseover], [onfocus]")
            
            for elem in js_elements[:10]:
                try:
                    interactions.append({
                        'tag': elem.tag_name,
                        'events': [attr for attr in ['onload', 'onchange', 'onsubmit', 'onmouseover', 'onfocus'] 
                                 if elem.get_attribute(attr)],
                        'id': elem.get_attribute('id'),
                        'class': elem.get_attribute('class')
                    })
                except:
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error analyzing JS interactions: {str(e)}")
        
        return interactions
    
    def _check_shadow_dom(self) -> List[Dict[str, Any]]:
        """Check for Shadow DOM elements"""
        shadow_elements = []
        
        try:
            # Execute JavaScript to find shadow roots
            script = """
            var elements = document.querySelectorAll('*');
            var shadowElements = [];
            for (var i = 0; i < elements.length; i++) {
                if (elements[i].shadowRoot) {
                    shadowElements.push({
                        tagName: elements[i].tagName,
                        id: elements[i].id,
                        className: elements[i].className
                    });
                }
            }
            return shadowElements;
            """
            
            shadow_elements = self.selenium_driver.execute_script(script)
            
        except Exception as e:
            self.logger.warning(f"Error checking Shadow DOM: {str(e)}")
        
        return shadow_elements
    
    def _analyze_iframes(self) -> List[Dict[str, Any]]:
        """Analyze iframe elements"""
        iframes = []
        
        try:
            iframe_elements = self.selenium_driver.find_elements(By.TAG_NAME, "iframe")
            
            for iframe in iframe_elements:
                try:
                    iframes.append({
                        'src': iframe.get_attribute('src'),
                        'name': iframe.get_attribute('name'),
                        'id': iframe.get_attribute('id'),
                        'width': iframe.get_attribute('width'),
                        'height': iframe.get_attribute('height')
                    })
                except:
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error analyzing iframes: {str(e)}")
        
        return iframes
    
    def _analyze_form_validations(self) -> List[Dict[str, Any]]:
        """Analyze form validation patterns"""
        validations = []
        
        try:
            form_inputs = self.selenium_driver.find_elements(By.CSS_SELECTOR,
                "input[required], input[pattern], input[min], input[max], input[minlength], input[maxlength]")
            
            for input_elem in form_inputs:
                try:
                    validation_info = {
                        'name': input_elem.get_attribute('name'),
                        'type': input_elem.get_attribute('type'),
                        'required': bool(input_elem.get_attribute('required')),
                        'pattern': input_elem.get_attribute('pattern'),
                        'min': input_elem.get_attribute('min'),
                        'max': input_elem.get_attribute('max'),
                        'minlength': input_elem.get_attribute('minlength'),
                        'maxlength': input_elem.get_attribute('maxlength')
                    }
                    validations.append(validation_info)
                except:
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Error analyzing form validations: {str(e)}")
        
        return validations
    
    def _combine_analysis_results(self, playwright_data: Dict, selenium_data: Dict) -> Dict[str, Any]:
        """Combine Playwright and Selenium analysis results"""
        self.logger.info("🧩 Combining Playwright and Selenium analysis results...")
        
        combined = {
            'url': playwright_data.get('base_url', selenium_data.get('url', '')),
            'playwright_analysis': playwright_data,
            'selenium_analysis': selenium_data,
            'combined_metrics': {
                'total_pages': len(playwright_data.get('pages', {})),
                'total_forms': len(playwright_data.get('forms', [])),
                'total_api_endpoints': len(playwright_data.get('api_endpoints', [])),
                'additional_selenium_elements': sum(len(v) for v in selenium_data.get('additional_elements', {}).values()),
                'javascript_interactions': len(selenium_data.get('javascript_interactions', [])),
                'iframe_elements': len(selenium_data.get('iframe_elements', []))
            }
        }
        
        self.logger.info(f"📊 Combined analysis metrics: {combined['combined_metrics']}")
        return combined
    
    def _generate_enhanced_test_cases(self, analysis: Dict, max_cases: int) -> List[Dict[str, Any]]:
        """Generate enhanced test cases from combined analysis"""
        test_cases = []
        case_id = 1
        
        # Get analysis data
        playwright_data = analysis.get('playwright_analysis', {})
        selenium_data = analysis.get('selenium_analysis', {})
        
        # Generate form-based test cases
        for form in playwright_data.get('forms', []):
            test_cases.extend(self._generate_form_test_cases(form, case_id))
            case_id += len(test_cases)
        
        # Generate navigation test cases
        pages = playwright_data.get('pages', {})
        if pages:
            test_cases.extend(self._generate_navigation_test_cases(pages, case_id))
            case_id += 5
        
        # Generate interactive element test cases
        selenium_elements = selenium_data.get('additional_elements', {})
        if selenium_elements:
            test_cases.extend(self._generate_interaction_test_cases(selenium_elements, case_id))
            case_id += 10
        
        # Generate JavaScript interaction test cases
        js_interactions = selenium_data.get('javascript_interactions', [])
        if js_interactions:
            test_cases.extend(self._generate_js_test_cases(js_interactions, case_id))
        
        return test_cases[:max_cases]
    
    def _generate_form_test_cases(self, form: Dict, start_id: int) -> List[Dict[str, Any]]:
        """Generate comprehensive test cases for forms"""
        test_cases = []
        
        # Positive form submission test
        test_cases.append({
            'id': start_id,
            'name': f"Form Submission - Valid Data",
            'description': f"Test successful form submission with valid data",
            'category': 'Functional',
            'priority': 'High',
            'steps': [
                "Navigate to form page",
                "Fill all required fields with valid data",
                "Submit the form",
                "Verify successful submission"
            ],
            'expectedResult': "Form should be submitted successfully",
            'actualResult': "",
            'status': "Not Run",
            'tags': ['form', 'positive-test'],
            'form_details': form
        })
        
        # Negative form validation test
        test_cases.append({
            'id': start_id + 1,
            'name': f"Form Validation - Invalid Data",
            'description': f"Test form validation with invalid data",
            'category': 'Functional',
            'priority': 'High',
            'steps': [
                "Navigate to form page",
                "Leave required fields empty",
                "Submit the form",
                "Verify validation messages appear"
            ],
            'expectedResult': "Validation errors should be displayed",
            'actualResult': "",
            'status': "Not Run",
            'tags': ['form', 'validation', 'negative-test']
        })
        
        return test_cases
    
    def _generate_navigation_test_cases(self, pages: Dict, start_id: int) -> List[Dict[str, Any]]:
        """Generate navigation test cases"""
        test_cases = []
        
        test_cases.append({
            'id': start_id,
            'name': "Site Navigation Test",
            'description': "Test main site navigation functionality",
            'category': 'Functional',
            'priority': 'Medium',
            'steps': [
                "Navigate to homepage",
                "Test all main navigation links",
                "Verify pages load correctly",
                "Check for broken links"
            ],
            'expectedResult': "All navigation should work correctly",
            'actualResult': "",
            'status': "Not Run",
            'tags': ['navigation', 'smoke-test']
        })
        
        return test_cases
    
    def _generate_interaction_test_cases(self, elements: Dict, start_id: int) -> List[Dict[str, Any]]:
        """Generate test cases for interactive elements"""
        test_cases = []
        
        if elements.get('clickable_elements'):
            test_cases.append({
                'id': start_id,
                'name': "Interactive Elements Test",
                'description': "Test all clickable interactive elements",
                'category': 'UI',
                'priority': 'Medium',
                'steps': [
                    "Identify all clickable elements",
                    "Test each element's click functionality",
                    "Verify expected responses",
                    "Check for JavaScript errors"
                ],
                'expectedResult': "All interactive elements should respond correctly",
                'actualResult': "",
                'status': "Not Run",
                'tags': ['interaction', 'ui']
            })
        
        return test_cases
    
    def _generate_js_test_cases(self, interactions: List, start_id: int) -> List[Dict[str, Any]]:
        """Generate JavaScript interaction test cases"""
        test_cases = []
        
        if interactions:
            test_cases.append({
                'id': start_id,
                'name': "JavaScript Events Test",
                'description': "Test JavaScript event handlers and interactions",
                'category': 'Functional',
                'priority': 'Medium',
                'steps': [
                    "Identify elements with JS event handlers",
                    "Trigger each event type",
                    "Verify expected behavior",
                    "Check console for errors"
                ],
                'expectedResult': "JavaScript events should work without errors",
                'actualResult': "",
                'status': "Not Run",
                'tags': ['javascript', 'events']
            })
        
        return test_cases
    
    def _generate_performance_tests(self, url: str) -> List[Dict[str, Any]]:
        """Generate performance test cases"""
        return [
            {
                'id': 1000,
                'name': f"Page Load Performance - {url}",
                'description': "Verify page load times meet performance requirements",
                'category': 'Performance',
                'priority': 'Medium',
                'steps': [
                    "Measure page load time",
                    "Check resource loading times",
                    "Verify performance metrics",
                    "Run Lighthouse audit"
                ],
                'expectedResult': "Page should load within 3 seconds",
                'actualResult': "",
                'status': "Not Run",
                'tags': ['performance', 'load-time']
            }
        ]
    
    def _generate_accessibility_tests(self, url: str) -> List[Dict[str, Any]]:
        """Generate accessibility test cases"""
        return [
            {
                'id': 2000,
                'name': f"Accessibility Compliance - {url}",
                'description': "Test website accessibility standards compliance",
                'category': 'Accessibility',
                'priority': 'Medium',
                'steps': [
                    "Run accessibility scanner",
                    "Check for alt text on images",
                    "Verify keyboard navigation",
                    "Test with screen reader"
                ],
                'expectedResult': "Website should meet WCAG 2.1 AA standards",
                'actualResult': "",
                'status': "Not Run",
                'tags': ['accessibility', 'wcag']
            }
        ]
    
    def _generate_security_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate security test cases"""
        test_cases = []
        
        forms = analysis.get('playwright_analysis', {}).get('forms', [])
        if forms:
            test_cases.append({
                'id': 3000,
                'name': "Form Security Test",
                'description': "Test form security and injection vulnerabilities",
                'category': 'Security',
                'priority': 'High',
                'steps': [
                    "Test for SQL injection vulnerabilities",
                    "Test for XSS vulnerabilities",
                    "Verify CSRF protection",
                    "Check input sanitization"
                ],
                'expectedResult': "Forms should be secure against common attacks",
                'actualResult': "",
                'status': "Not Run",
                'tags': ['security', 'forms']
            })
        
        return test_cases
    
    def _generate_api_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate API test cases"""
        test_cases = []
        
        api_endpoints = analysis.get('playwright_analysis', {}).get('api_endpoints', [])
        if api_endpoints:
            test_cases.append({
                'id': 4000,
                'name': "API Endpoints Test",
                'description': "Test discovered API endpoints functionality",
                'category': 'API',
                'priority': 'Medium',
                'steps': [
                    "Test each discovered API endpoint",
                    "Verify response formats",
                    "Test error handling",
                    "Check authentication if required"
                ],
                'expectedResult': "API endpoints should respond correctly",
                'actualResult': "",
                'status': "Not Run",
                'tags': ['api', 'endpoints']
            })
        
        return test_cases

# Global instance
enhanced_test_generator = EnhancedTestGenerator()
