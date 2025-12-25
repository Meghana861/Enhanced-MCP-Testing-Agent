"""
Enhanced Website Analyzer Agent
Merges dynamic and comprehensive website analysis with API endpoint detection
"""
import asyncio
import json
import re
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
import time

class WebsiteAnalyzerAgent:
    """
    Enhanced website analyzer that combines comprehensive discovery with API detection
    """
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout
        self.discovered_urls = set()
        self.api_endpoints = set()
        self.forms = []
        self.interactive_elements = {}
        self.dynamic_content_areas = []
        self.visual_elements = []
        self.performance_metrics = {}
        self.analysis_results = {}
        
    async def analyze_website_comprehensive(self, base_url: str, max_pages: int = 10) -> Dict[str, Any]:
        """
        Perform comprehensive website analysis with enhanced API detection
        """
        start_time = time.time()
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            
            try:
                # Initialize comprehensive analysis results
                self.analysis_results = {
                    'base_url': base_url,
                    'analysis_timestamp': datetime.now().isoformat(),
                    'pages': {},
                    'forms': [],
                    'api_endpoints': [],
                    'interactive_elements': {},
                    'dynamic_content_areas': [],
                    'visual_elements': [],
                    'performance_metrics': {},
                    'navigation_structure': {},
                    'technology_stack': {},
                    'security_features': {},
                    'accessibility_features': {},
                    'test_categories': {
                        'functional': [],
                        'api': [],
                        'visual': [],
                        'performance': [],
                        'security': [],
                        'accessibility': []
                    },
                    'discovery_summary': {}
                }
                
                page = await context.new_page()
                
                # Setup comprehensive monitoring
                await self._setup_comprehensive_monitoring(page)
                
                # Analyze the main page first
                await self._analyze_page_comprehensive(page, base_url, is_main_page=True)
                
                # Discover and analyze additional pages
                pages_analyzed = 1
                urls_to_analyze = list(self.discovered_urls)[:max_pages-1]
                
                for url in urls_to_analyze:
                    if pages_analyzed >= max_pages:
                        break
                    try:
                        await self._analyze_page_comprehensive(page, url)
                        pages_analyzed += 1
                        await asyncio.sleep(1)  # Rate limiting
                    except Exception as e:
                        print(f"Error analyzing {url}: {str(e)}")
                        continue
                
                # Enhanced API endpoint discovery
                await self._discover_api_endpoints_advanced(page, base_url)
                
                # Visual regression test discovery
                await self._discover_visual_test_areas(page)
                
                # Performance audit points
                await self._identify_performance_test_areas(page)
                
                # Compile comprehensive discovery summary
                self._compile_comprehensive_summary()
                
                analysis_duration = time.time() - start_time
                self.analysis_results['analysis_duration'] = analysis_duration
                
                await browser.close()
                return self.analysis_results
                
            except Exception as e:
                await browser.close()
                raise Exception(f"Enhanced website analysis failed: {str(e)}")
    
    async def _setup_comprehensive_monitoring(self, page: Page):
        """Setup comprehensive network and event monitoring"""
        
        # Network request monitoring for API discovery
        def handle_request(request):
            url = request.url
            method = request.method
            
            # Enhanced API pattern detection
            api_patterns = [
                r'/api/',
                r'/v\d+/',
                r'/rest/',
                r'/graphql',
                r'\.json',
                r'/services/',
                r'/webapi/',
                r'/endpoint'
            ]
            
            for pattern in api_patterns:
                if re.search(pattern, url, re.IGNORECASE):
                    self.api_endpoints.add({
                        'url': url,
                        'method': method,
                        'type': 'detected_request',
                        'pattern_matched': pattern
                    })
                    break
        
        def handle_response(response):
            url = response.url
            status = response.status
            content_type = response.headers.get('content-type', '')
            
            # API response detection
            if any(pattern in url.lower() for pattern in ['/api/', '/v1/', '/v2/', '/graphql', '.json']):
                self.api_endpoints.add({
                    'url': url,
                    'method': 'GET',
                    'type': 'detected_response',
                    'status': status,
                    'content_type': content_type
                })
        
        # Console log monitoring for API calls
        def handle_console(msg):
            text = msg.text
            # Look for fetch/axios API calls in console
            if any(keyword in text.lower() for keyword in ['fetch', 'axios', 'api', 'xhr']):
                # Extract potential API URLs from console messages
                url_pattern = r'https?://[^\s\'"<>]+'
                urls = re.findall(url_pattern, text)
                for url in urls:
                    if any(pattern in url.lower() for pattern in ['/api/', '/v1/', '/v2/']):
                        self.api_endpoints.add({
                            'url': url,
                            'method': 'UNKNOWN',
                            'type': 'console_detected',
                            'source': 'console_log'
                        })
        
        page.on('request', handle_request)
        page.on('response', handle_response)
        page.on('console', handle_console)
    
    async def _analyze_page_comprehensive(self, page: Page, url: str, is_main_page: bool = False):
        """Comprehensive page analysis with enhanced discovery"""
        try:
            print(f"🔍 Analyzing page comprehensively: {url}")
            
            # Navigate and measure performance
            start_time = time.time()
            response = await page.goto(url, wait_until='networkidle', timeout=self.timeout)
            load_time = time.time() - start_time
            
            if not response or response.status >= 400:
                print(f"⚠️ Failed to load {url}: Status {response.status if response else 'No response'}")
                return
            
            # Wait for dynamic content
            await page.wait_for_timeout(3000)
            
            page_data = {
                'url': url,
                'title': await page.title(),
                'status_code': response.status,
                'load_time': load_time,
                'forms': [],
                'links': [],
                'interactive_elements': {},
                'api_calls': [],
                'dynamic_content': [],
                'visual_elements': [],
                'performance_data': {},
                'meta_data': {},
                'technology_indicators': []
            }
            
            # Enhanced form discovery
            forms = await self._discover_forms_enhanced(page, url)
            page_data['forms'] = forms
            self.forms.extend(forms)
            
            # Enhanced link discovery
            if is_main_page:
                links = await self._discover_links_enhanced(page, url)
                page_data['links'] = links
            
            # Interactive elements discovery
            interactive_elements = await self._discover_interactive_elements_enhanced(page)
            page_data['interactive_elements'] = interactive_elements
            
            # Dynamic content areas
            dynamic_areas = await self._discover_dynamic_content_enhanced(page)
            page_data['dynamic_content'] = dynamic_areas
            
            # Visual elements for regression testing
            visual_elements = await self._discover_visual_elements(page)
            page_data['visual_elements'] = visual_elements
            
            # Performance metrics
            performance_data = await self._collect_performance_metrics(page)
            page_data['performance_data'] = performance_data
            
            # Technology detection
            tech_indicators = await self._detect_technologies_enhanced(page)
            page_data['technology_indicators'] = tech_indicators
            
            # Store page analysis
            self.analysis_results['pages'][url] = page_data
            
        except Exception as e:
            print(f"❌ Error in comprehensive analysis of {url}: {str(e)}")
    
    async def _discover_forms_enhanced(self, page: Page, base_url: str) -> List[Dict[str, Any]]:
        """Enhanced form discovery with validation and business logic detection"""
        try:
            forms = []
            form_elements = await page.query_selector_all('form')
            
            for i, form in enumerate(form_elements):
                form_data = {
                    'form_index': i,
                    'action': await form.get_attribute('action') or '',
                    'method': (await form.get_attribute('method') or 'GET').upper(),
                    'fields': [],
                    'validation_attributes': {},
                    'submit_buttons': [],
                    'business_context': '',
                    'test_priority': 'medium'
                }
                
                # Make action URL absolute
                if form_data['action']:
                    form_data['action'] = urljoin(base_url, form_data['action'])
                
                # Enhanced field discovery
                inputs = await form.query_selector_all('input, select, textarea')
                for input_elem in inputs:
                    field_data = {
                        'type': await input_elem.get_attribute('type') or 'text',
                        'name': await input_elem.get_attribute('name') or '',
                        'id': await input_elem.get_attribute('id') or '',
                        'placeholder': await input_elem.get_attribute('placeholder') or '',
                        'required': await input_elem.get_attribute('required') is not None,
                        'max_length': await input_elem.get_attribute('maxlength'),
                        'min_length': await input_elem.get_attribute('minlength'),
                        'pattern': await input_elem.get_attribute('pattern'),
                        'validation_message': await input_elem.get_attribute('title') or '',
                        'tag_name': await input_elem.evaluate('el => el.tagName.toLowerCase()'),
                        'test_data_type': self._determine_test_data_type(
                            await input_elem.get_attribute('type') or 'text',
                            await input_elem.get_attribute('name') or '',
                            await input_elem.get_attribute('placeholder') or ''
                        )
                    }
                    
                    if field_data['type'] != 'submit':
                        form_data['fields'].append(field_data)
                    else:
                        form_data['submit_buttons'].append(field_data)
                
                # Determine business context and priority
                form_data['business_context'] = self._determine_business_context(form_data)
                form_data['test_priority'] = self._determine_test_priority(form_data)
                
                forms.append(form_data)
            
            return forms
        except Exception as e:
            print(f"Error in enhanced form discovery: {str(e)}")
            return []
    
    async def _discover_api_endpoints_advanced(self, page: Page, base_url: str):
        """Advanced API endpoint discovery using multiple techniques"""
        try:
            # 1. JavaScript analysis for API calls
            js_api_calls = await page.evaluate("""
                () => {
                    const apiCalls = [];
                    
                    // Check for common API patterns in scripts
                    const scripts = document.querySelectorAll('script');
                    scripts.forEach(script => {
                        if (script.textContent) {
                            const text = script.textContent;
                            
                            // Look for fetch calls
                            const fetchMatches = text.match(/fetch\\s*\\(\\s*['"`]([^'"`]+)['"`]/g);
                            if (fetchMatches) {
                                fetchMatches.forEach(match => {
                                    const url = match.match(/['"`]([^'"`]+)['"`]/);
                                    if (url && url[1]) {
                                        apiCalls.push({
                                            url: url[1],
                                            method: 'GET',
                                            type: 'fetch_detected',
                                            source: 'javascript_analysis'
                                        });
                                    }
                                });
                            }
                            
                            // Look for axios calls
                            const axiosMatches = text.match(/axios\\.(get|post|put|delete|patch)\\s*\\(\\s*['"`]([^'"`]+)['"`]/g);
                            if (axiosMatches) {
                                axiosMatches.forEach(match => {
                                    const parts = match.match(/axios\\.(get|post|put|delete|patch)\\s*\\(\\s*['"`]([^'"`]+)['"`]/);
                                    if (parts && parts[2]) {
                                        apiCalls.push({
                                            url: parts[2],
                                            method: parts[1].toUpperCase(),
                                            type: 'axios_detected',
                                            source: 'javascript_analysis'
                                        });
                                    }
                                });
                            }
                            
                            // Look for XMLHttpRequest
                            const xhrMatches = text.match(/xhr\\.open\\s*\\(\\s*['"`]([^'"`]+)['"`]\\s*,\\s*['"`]([^'"`]+)['"`]/g);
                            if (xhrMatches) {
                                xhrMatches.forEach(match => {
                                    const parts = match.match(/['"`]([^'"`]+)['"`]\\s*,\\s*['"`]([^'"`]+)['"`]/);
                                    if (parts && parts[2]) {
                                        apiCalls.push({
                                            url: parts[2],
                                            method: parts[1],
                                            type: 'xhr_detected',
                                            source: 'javascript_analysis'
                                        });
                                    }
                                });
                            }
                        }
                    });
                    
                    return apiCalls;
                }
            """)
            
            # Add discovered API calls
            for api_call in js_api_calls:
                # Make URL absolute if relative
                if api_call['url'].startswith('/'):
                    api_call['url'] = urljoin(base_url, api_call['url'])
                self.api_endpoints.add(json.dumps(api_call))
            
            # 2. Look for data attributes that might indicate API endpoints
            data_api_elements = await page.query_selector_all('[data-api], [data-endpoint], [data-url]')
            for element in data_api_elements:
                for attr in ['data-api', 'data-endpoint', 'data-url']:
                    value = await element.get_attribute(attr)
                    if value and ('api' in value.lower() or value.startswith('/')):
                        self.api_endpoints.add(json.dumps({
                            'url': urljoin(base_url, value) if value.startswith('/') else value,
                            'method': 'GET',
                            'type': 'data_attribute_detected',
                            'source': f'data_attribute_{attr}'
                        }))
            
            # 3. Look for links that might be API endpoints
            api_links = await page.query_selector_all('a[href*="api"], a[href*="json"], a[href*="xml"]')
            for link in api_links:
                href = await link.get_attribute('href')
                if href:
                    self.api_endpoints.add(json.dumps({
                        'url': urljoin(base_url, href),
                        'method': 'GET',
                        'type': 'link_detected',
                        'source': 'api_link_analysis'
                    }))
            
        except Exception as e:
            print(f"Error in advanced API discovery: {str(e)}")
    
    async def _discover_visual_elements(self, page: Page) -> List[Dict[str, Any]]:
        """Discover elements for visual regression testing"""
        try:
            visual_elements = []
            
            # Key visual elements to track
            selectors = [
                {'selector': 'header', 'name': 'header', 'priority': 'high'},
                {'selector': 'nav', 'name': 'navigation', 'priority': 'high'},
                {'selector': 'main', 'name': 'main_content', 'priority': 'high'},
                {'selector': 'footer', 'name': 'footer', 'priority': 'medium'},
                {'selector': '.hero', 'name': 'hero_section', 'priority': 'high'},
                {'selector': '.banner', 'name': 'banner', 'priority': 'medium'},
                {'selector': 'form', 'name': 'forms', 'priority': 'high'},
                {'selector': '.modal', 'name': 'modals', 'priority': 'medium'},
                {'selector': '.carousel', 'name': 'carousels', 'priority': 'medium'},
                {'selector': '.gallery', 'name': 'galleries', 'priority': 'low'}
            ]
            
            for item in selectors:
                elements = await page.query_selector_all(item['selector'])
                for i, element in enumerate(elements):
                    # Get element bounds for screenshot area
                    bounds = await element.bounding_box()
                    if bounds:
                        visual_elements.append({
                            'selector': item['selector'],
                            'name': f"{item['name']}_{i+1}",
                            'priority': item['priority'],
                            'bounds': bounds,
                            'test_type': 'visual_regression'
                        })
            
            return visual_elements
        except Exception as e:
            print(f"Error discovering visual elements: {str(e)}")
            return []
    
    async def _collect_performance_metrics(self, page: Page) -> Dict[str, Any]:
        """Collect performance metrics for testing"""
        try:
            # Get performance timing data
            performance_data = await page.evaluate("""
                () => {
                    const timing = performance.timing;
                    const navigation = performance.navigation;
                    
                    return {
                        loadTime: timing.loadEventEnd - timing.navigationStart,
                        domContentLoaded: timing.domContentLoadedEventEnd - timing.navigationStart,
                        firstPaint: performance.getEntriesByType('paint')[0]?.startTime || 0,
                        firstContentfulPaint: performance.getEntriesByType('paint')[1]?.startTime || 0,
                        navigationStart: timing.navigationStart,
                        navigationType: navigation.type
                    };
                }
            """)
            
            # Get resource loading data
            resources = await page.evaluate("""
                () => {
                    return performance.getEntriesByType('resource').map(resource => ({
                        name: resource.name,
                        duration: resource.duration,
                        size: resource.transferSize || 0,
                        type: resource.initiatorType
                    }));
                }
            """)
            
            performance_data['resources'] = resources
            performance_data['total_resources'] = len(resources)
            performance_data['total_size'] = sum(r.get('size', 0) for r in resources)
            
            return performance_data
        except Exception as e:
            print(f"Error collecting performance metrics: {str(e)}")
            return {}
    
    def _determine_test_data_type(self, field_type: str, field_name: str, placeholder: str) -> str:
        """Determine appropriate test data type for field"""
        field_name_lower = field_name.lower()
        placeholder_lower = placeholder.lower()
        
        if field_type == 'email' or 'email' in field_name_lower or 'email' in placeholder_lower:
            return 'email'
        elif field_type == 'password' or 'password' in field_name_lower:
            return 'password'
        elif field_type == 'tel' or 'phone' in field_name_lower or 'mobile' in field_name_lower:
            return 'phone'
        elif field_type == 'number' or 'age' in field_name_lower or 'quantity' in field_name_lower:
            return 'number'
        elif field_type == 'date' or 'date' in field_name_lower:
            return 'date'
        elif 'name' in field_name_lower:
            return 'name'
        elif 'address' in field_name_lower:
            return 'address'
        elif 'city' in field_name_lower:
            return 'city'
        elif 'country' in field_name_lower:
            return 'country'
        else:
            return 'text'
    
    def _determine_business_context(self, form_data: Dict[str, Any]) -> str:
        """Determine business context of the form"""
        field_names = [field['name'].lower() for field in form_data['fields']]
        
        if any('login' in name or 'signin' in name for name in field_names):
            return 'authentication'
        elif any('register' in name or 'signup' in name for name in field_names):
            return 'registration'
        elif any('contact' in name or 'message' in name for name in field_names):
            return 'contact'
        elif any('search' in name for name in field_names):
            return 'search'
        elif any('payment' in name or 'card' in name or 'billing' in name for name in field_names):
            return 'payment'
        elif any('checkout' in name or 'order' in name for name in field_names):
            return 'checkout'
        else:
            return 'general'
    
    def _determine_test_priority(self, form_data: Dict[str, Any]) -> str:
        """Determine test priority based on business context"""
        context = form_data['business_context']
        
        if context in ['authentication', 'payment', 'checkout']:
            return 'critical'
        elif context in ['registration', 'contact']:
            return 'high'
        elif context in ['search']:
            return 'medium'
        else:
            return 'low'
    
    # ... (include other helper methods from the original comprehensive analyzer)
    
    def _compile_comprehensive_summary(self):
        """Compile comprehensive discovery summary with test categories"""
        # Convert api_endpoints set to list for JSON serialization
        api_endpoints_list = []
        for endpoint_str in self.api_endpoints:
            try:
                if isinstance(endpoint_str, str):
                    api_endpoints_list.append(json.loads(endpoint_str))
                else:
                    api_endpoints_list.append(endpoint_str)
            except json.JSONDecodeError:
                api_endpoints_list.append({'url': endpoint_str, 'type': 'legacy'})
        
        summary = {
            'total_pages_analyzed': len(self.analysis_results['pages']),
            'total_forms_found': len(self.forms),
            'total_api_endpoints': len(api_endpoints_list),
            'interactive_elements_count': sum(
                len(elements) for page in self.analysis_results['pages'].values()
                for elements in page.get('interactive_elements', {}).values()
            ),
            'dynamic_content_areas': sum(
                len(page.get('dynamic_content', [])) for page in self.analysis_results['pages'].values()
            ),
            'visual_elements_count': sum(
                len(page.get('visual_elements', [])) for page in self.analysis_results['pages'].values()
            ),
            'testable_areas': [],
            'test_categories': {
                'functional': 0,
                'api': 0,
                'visual': 0,
                'performance': 0,
                'security': 0,
                'accessibility': 0
            }
        }
        
        # Categorize testable areas
        testable_areas = []
        
        # Functional tests from forms
        for form in self.forms:
            testable_areas.append({
                'type': 'functional',
                'subtype': 'form',
                'description': f"Form with {len(form['fields'])} fields - {form['business_context']}",
                'priority': form['test_priority'],
                'test_types': ['functional', 'validation', 'security']
            })
            summary['test_categories']['functional'] += 3  # positive, negative, boundary
            summary['test_categories']['security'] += 2   # XSS, SQL injection
        
        # API tests
        for endpoint in api_endpoints_list:
            testable_areas.append({
                'type': 'api',
                'description': f"API endpoint: {endpoint.get('url', 'Unknown')}",
                'method': endpoint.get('method', 'GET'),
                'priority': 'high',
                'test_types': ['api', 'performance', 'security']
            })
            summary['test_categories']['api'] += 2        # availability, response validation
            summary['test_categories']['performance'] += 1
        
        # Visual regression tests
        for page_url, page_data in self.analysis_results['pages'].items():
            visual_elements = page_data.get('visual_elements', [])
            if visual_elements:
                testable_areas.append({
                    'type': 'visual',
                    'description': f"Visual regression for {len(visual_elements)} elements on {page_url}",
                    'priority': 'medium',
                    'test_types': ['visual_regression']
                })
                summary['test_categories']['visual'] += len(visual_elements)
        
        # Performance tests for each page
        for page_url in self.analysis_results['pages'].keys():
            testable_areas.append({
                'type': 'performance',
                'description': f"Performance audit for {page_url}",
                'priority': 'medium',
                'test_types': ['performance', 'lighthouse_audit']
            })
            summary['test_categories']['performance'] += 1
        
        summary['testable_areas'] = testable_areas
        self.analysis_results['discovery_summary'] = summary
        self.analysis_results['api_endpoints'] = api_endpoints_list
        self.analysis_results['forms'] = self.forms
        
        print(f"🎯 Comprehensive Discovery Summary:")
        print(f"   📄 Pages analyzed: {summary['total_pages_analyzed']}")
        print(f"   📝 Forms found: {summary['total_forms_found']}")
        print(f"   🔗 API endpoints: {summary['total_api_endpoints']}")
        print(f"   🎮 Interactive elements: {summary['interactive_elements_count']}")
        print(f"   🖼️ Visual elements: {summary['visual_elements_count']}")
        print(f"   🎯 Test categories:")
        for category, count in summary['test_categories'].items():
            if count > 0:
                print(f"      🔸 {category.title()}: {count} tests")

# Global instance
enhanced_website_analyzer = WebsiteAnalyzerAgent()
