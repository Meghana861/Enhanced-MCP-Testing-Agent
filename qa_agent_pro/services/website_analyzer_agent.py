"""
Website Analyzer Agent
Enhanced comprehensive website analyzer for deep crawling and discovery
Combines static analysis, dynamic analysis, security scanning, and API discovery
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Set, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import requests
from urllib.parse import urljoin, urlparse, parse_qs
import json
from datetime import datetime
import time
import re
import hashlib

class WebsiteAnalyzerAgent:
    """
    Enhanced comprehensive website analyzer that performs deep crawling and discovery
    Combines all analysis capabilities into a single powerful agent
    """
    
    def __init__(self, max_pages: int = 50, max_depth: int = 3):
        """
        Initialize the Website Analyzer Agent
        
        Args:
            max_pages: Maximum number of pages to analyze
            max_depth: Maximum crawl depth
        """
        self.max_pages = max_pages
        self.max_depth = max_depth
        
        # Discovery results
        self.website_map = {
            'pages': {},
            'api_endpoints': set(),
            'forms': [],
            'interactive_elements': {},
            'dynamic_content_areas': [],
            'navigation_structure': {},
            'security_findings': [],
            'performance_metrics': {},
            'testable_areas': []
        }
        
        # Analysis state
        self.analyzed_urls = set()
        self.discovered_domains = set()
        self.session_cookies = {}
        
    async def perform_deep_discovery(self, base_url: str, discovery_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform comprehensive deep discovery and analysis of the website
        
        Args:
            base_url: Base URL to start discovery
            discovery_config: Configuration for discovery depth and scope
            
        Returns:
            Complete website map with all discovered elements
        """
        config = discovery_config or self._get_default_discovery_config()
        
        discovery_result = {
            'base_url': base_url,
            'discovery_started': datetime.now().isoformat(),
            'config': config,
            'website_map': {},
            'summary': {},
            'recommendations': [],
            'testable_scenarios': []
        }
        
        try:
            logging.info(f"Starting deep discovery for: {base_url}")
            
            # Initialize browser for dynamic analysis
            driver = self._initialize_enhanced_driver()
            
            # Phase 1: Deep Crawling and Page Discovery
            await self._perform_deep_crawl(driver, base_url, config)
            
            # Phase 2: API Endpoint Discovery
            await self._discover_api_endpoints(driver, base_url, config)
            
            # Phase 3: Dynamic Content Analysis
            await self._analyze_dynamic_content(driver, config)
            
            # Phase 4: Interactive Elements Discovery
            await self._discover_interactive_elements(driver, config)
            
            # Phase 5: Security Analysis
            await self._perform_security_discovery(base_url, config)
            
            # Phase 6: Performance Analysis
            await self._analyze_performance_metrics(config)
            
            # Phase 7: Generate Testable Areas
            self._identify_testable_areas()
            
            driver.quit()
            
            # Compile final website map
            discovery_result['website_map'] = self._compile_website_map()
            discovery_result['summary'] = self._generate_discovery_summary()
            discovery_result['recommendations'] = self._generate_comprehensive_recommendations()
            discovery_result['testable_scenarios'] = self._generate_testable_scenarios()
            
            discovery_result['discovery_completed'] = datetime.now().isoformat()
            
            logging.info(f"Deep discovery completed. Found {len(self.website_map['pages'])} pages, "
                        f"{len(self.website_map['api_endpoints'])} API endpoints, "
                        f"{len(self.website_map['forms'])} forms")
            
        except Exception as e:
            logging.error(f"Deep discovery failed: {str(e)}")
            discovery_result['error'] = str(e)
        
        return discovery_result
    
    async def _perform_deep_crawl(self, driver: webdriver, base_url: str, config: Dict[str, Any]):
        """Perform deep crawling to discover all pages and content"""
        pages_to_crawl = [(base_url, 0, None)]  # (url, depth, parent_url)
        
        while pages_to_crawl and len(self.analyzed_urls) < self.max_pages:
            current_url, depth, parent_url = pages_to_crawl.pop(0)
            
            if current_url in self.analyzed_urls or depth > self.max_depth:
                continue
            
            if not self._is_crawlable_url(current_url, base_url):
                continue
            
            self.analyzed_urls.add(current_url)
            
            # Analyze current page comprehensively
            page_analysis = await self._analyze_page_comprehensively(driver, current_url, parent_url)
            self.website_map['pages'][current_url] = page_analysis
            
            # Discover new URLs to crawl
            if depth < self.max_depth:
                new_urls = self._extract_all_urls(page_analysis, current_url)
                for url in new_urls:
                    if url not in self.analyzed_urls:
                        pages_to_crawl.append((url, depth + 1, current_url))
            
            # Brief pause to avoid overwhelming the server
            await asyncio.sleep(0.3)
    
    async def _analyze_page_comprehensively(self, driver: webdriver, url: str, parent_url: Optional[str]) -> Dict[str, Any]:
        """Perform comprehensive analysis of a single page"""
        page_analysis = {
            'url': url,
            'parent_url': parent_url,
            'title': '',
            'meta_data': {},
            'content_analysis': {},
            'forms': [],
            'interactive_elements': {},
            'scripts': [],
            'styles': [],
            'images': [],
            'links': [],
            'api_calls': [],
            'dynamic_elements': [],
            'security_headers': {},
            'performance_metrics': {},
            'accessibility_score': 0,
            'seo_analysis': {},
            'errors': []
        }
        
        try:
            start_time = time.time()
            
            # Navigate to page
            driver.get(url)
            
            # Wait for initial load
            WebDriverWait(driver, 10).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
            
            # Basic page information
            page_analysis['title'] = driver.title
            page_analysis['final_url'] = driver.current_url  # Handle redirects
            
            # Get page source for static analysis
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Comprehensive content analysis
            page_analysis['content_analysis'] = self._analyze_page_content(soup, driver)
            
            # Meta data extraction
            page_analysis['meta_data'] = self._extract_comprehensive_metadata(soup)
            
            # Form analysis
            page_analysis['forms'] = self._analyze_all_forms(driver, soup)
            
            # Interactive elements discovery
            page_analysis['interactive_elements'] = self._discover_page_interactive_elements(driver)
            
            # Script analysis for API discovery
            page_analysis['scripts'], page_analysis['api_calls'] = self._analyze_scripts_and_apis(soup, driver)
            
            # Dynamic content detection
            page_analysis['dynamic_elements'] = await self._detect_dynamic_content(driver)
            
            # Security analysis
            page_analysis['security_headers'] = self._analyze_security_headers(url)
            
            # Performance metrics
            load_time = time.time() - start_time
            page_analysis['performance_metrics'] = self._collect_performance_metrics(driver, load_time)
            
            # Accessibility analysis
            page_analysis['accessibility_score'] = self._analyze_accessibility(soup)
            
            # SEO analysis
            page_analysis['seo_analysis'] = self._analyze_seo_factors(soup)
            
            # Extract all links and resources
            page_analysis['links'] = self._extract_all_links(soup, url)
            page_analysis['images'] = self._analyze_images(soup, url)
            page_analysis['styles'] = self._analyze_stylesheets(soup, url)
            
        except Exception as e:
            logging.error(f"Error analyzing page {url}: {str(e)}")
            page_analysis['errors'].append(str(e))
        
        return page_analysis
    
    async def _discover_api_endpoints(self, driver: webdriver, base_url: str, config: Dict[str, Any]):
        """Proactively discover API endpoints through multiple methods"""
        logging.info("Starting API endpoint discovery...")
        
        # Method 1: Static analysis of JavaScript files
        await self._analyze_javascript_for_apis()
        
        # Method 2: Network monitoring during page interactions
        await self._monitor_network_requests(driver)
        
        # Method 3: Common API path discovery
        await self._probe_common_api_paths(base_url)
        
        # Method 4: Form submission endpoint discovery
        await self._discover_form_endpoints()
        
        # Method 5: AJAX request interception
        await self._intercept_ajax_requests(driver)
    
    async def _analyze_javascript_for_apis(self):
        """Analyze JavaScript files to extract API endpoints"""
        api_patterns = [
            r'["\']([^"\']*\/api\/[^"\']*)["\']',
            r'fetch\s*\(\s*["\']([^"\']+)["\']',
            r'axios\.\w+\s*\(\s*["\']([^"\']+)["\']',
            r'jQuery\.ajax\s*\(\s*{\s*url\s*:\s*["\']([^"\']+)["\']',
            r'\$\.ajax\s*\(\s*{\s*url\s*:\s*["\']([^"\']+)["\']',
            r'XMLHttpRequest.*open\s*\(\s*["\']?\w+["\']?\s*,\s*["\']([^"\']+)["\']',
            r'endpoint\s*[:=]\s*["\']([^"\']+)["\']',
            r'baseURL\s*[:=]\s*["\']([^"\']+)["\']',
            r'["\']([^"\']*\/graphql[^"\']*)["\']',
            r'["\']([^"\']*\/rest\/[^"\']*)["\']'
        ]
        
        for page_url, page_data in self.website_map['pages'].items():
            for script in page_data.get('scripts', []):
                if script.get('content'):
                    for pattern in api_patterns:
                        matches = re.findall(pattern, script['content'], re.IGNORECASE)
                        for match in matches:
                            if self._is_valid_api_endpoint(match):
                                self.website_map['api_endpoints'].add(self._normalize_url(match, page_url))
    
    async def _monitor_network_requests(self, driver: webdriver):
        """Monitor network requests during page interactions"""
        # Enable network logging
        driver.execute_cdp_cmd('Network.enable', {})
        
        # Collect network requests for each page
        for page_url in list(self.website_map['pages'].keys())[:5]:  # Limit to first 5 pages
            try:
                driver.get(page_url)
                await asyncio.sleep(2)
                
                # Trigger common interactions
                await self._trigger_page_interactions(driver)
                
                # Get network logs
                logs = driver.get_log('performance')
                for log in logs:
                    message = json.loads(log['message'])
                    if message['message']['method'] == 'Network.requestWillBeSent':
                        url = message['message']['params']['request']['url']
                        if self._is_api_request(url):
                            self.website_map['api_endpoints'].add(url)
                            
            except Exception as e:
                logging.warning(f"Network monitoring failed for {page_url}: {str(e)}")
    
    async def _probe_common_api_paths(self, base_url: str):
        """Probe common API endpoint patterns"""
        common_paths = [
            '/api', '/api/v1', '/api/v2', '/api/v3',
            '/rest', '/rest/v1', '/rest/v2',
            '/graphql', '/graph',
            '/services', '/service',
            '/data', '/feed', '/feeds',
            '/json', '/xml',
            '/public/api', '/admin/api',
            '/mobile/api', '/app/api',
            '/oauth', '/auth', '/login', '/logout',
            '/users', '/user', '/account', '/profile',
            '/search', '/query'
        ]
        
        base_domain = urlparse(base_url).netloc
        
        for path in common_paths:
            test_url = f"{urlparse(base_url).scheme}://{base_domain}{path}"
            try:
                response = requests.head(test_url, timeout=5)
                if response.status_code in [200, 401, 403, 405]:  # Endpoint exists
                    self.website_map['api_endpoints'].add(test_url)
            except:
                continue
    
    async def _analyze_dynamic_content(self, driver: webdriver, config: Dict[str, Any]):
        """Analyze dynamic content areas and loaders"""
        logging.info("Analyzing dynamic content areas...")
        
        for page_url, page_data in self.website_map['pages'].items():
            try:
                driver.get(page_url)
                await asyncio.sleep(1)
                
                # Detect loading indicators
                loading_elements = driver.find_elements(By.CSS_SELECTOR, 
                    '[class*="load"], [class*="spin"], [id*="load"], [data-loading], .loader, .spinner')
                
                # Detect AJAX content containers
                ajax_containers = driver.find_elements(By.CSS_SELECTOR,
                    '[data-url], [data-src], [data-ajax], [data-remote]')
                
                # Detect infinite scroll areas
                scroll_areas = driver.find_elements(By.CSS_SELECTOR,
                    '[data-scroll], [class*="infinite"], [class*="lazy"]')
                
                dynamic_areas = []
                
                for element in loading_elements + ajax_containers + scroll_areas:
                    dynamic_area = {
                        'type': self._classify_dynamic_element(element),
                        'selector': self._generate_css_selector(element),
                        'attributes': self._extract_element_attributes(element),
                        'content_url': element.get_attribute('data-url') or element.get_attribute('data-src')
                    }
                    dynamic_areas.append(dynamic_area)
                
                self.website_map['dynamic_content_areas'].extend(dynamic_areas)
                
            except Exception as e:
                logging.warning(f"Dynamic content analysis failed for {page_url}: {str(e)}")
    
    async def _discover_interactive_elements(self, driver: webdriver, config: Dict[str, Any]):
        """Discover all interactive elements across the website"""
        logging.info("Discovering interactive elements...")
        
        interactive_types = {
            'buttons': 'button, input[type="button"], input[type="submit"], [role="button"]',
            'links': 'a[href]',
            'inputs': 'input, textarea, select',
            'clickable': '[onclick], [ng-click], [v-on:click], [data-click]',
            'draggable': '[draggable="true"], [data-draggable]',
            'dropdowns': '.dropdown, [data-toggle="dropdown"], select',
            'modals': '[data-modal], [data-toggle="modal"], .modal-trigger',
            'tabs': '[role="tab"], .tab, [data-tab]',
            'accordions': '[data-accordion], .accordion, [data-collapse]',
            'sliders': '[type="range"], .slider, [data-slider]',
            'file_uploads': 'input[type="file"]',
            'date_pickers': 'input[type="date"], input[type="datetime-local"], [data-datepicker]'
        }
        
        for page_url in list(self.website_map['pages'].keys())[:10]:  # Analyze top 10 pages
            try:
                driver.get(page_url)
                
                for element_type, selector in interactive_types.items():
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    if element_type not in self.website_map['interactive_elements']:
                        self.website_map['interactive_elements'][element_type] = []
                    
                    for element in elements:
                        element_info = {
                            'page_url': page_url,
                            'selector': self._generate_css_selector(element),
                            'text': element.text[:100],  # Limit text length
                            'attributes': self._extract_element_attributes(element),
                            'visible': element.is_displayed(),
                            'enabled': element.is_enabled()
                        }
                        self.website_map['interactive_elements'][element_type].append(element_info)
                
            except Exception as e:
                logging.warning(f"Interactive element discovery failed for {page_url}: {str(e)}")
    
    async def _perform_security_discovery(self, base_url: str, config: Dict[str, Any]):
        """Perform security-focused discovery"""
        logging.info("Performing security discovery...")
        
        # Check for common security endpoints
        security_paths = [
            '/.well-known/security.txt',
            '/robots.txt',
            '/sitemap.xml',
            '/.git',
            '/admin',
            '/wp-admin',
            '/phpmyadmin',
            '/test',
            '/debug',
            '/dev'
        ]
        
        for path in security_paths:
            test_url = urljoin(base_url, path)
            try:
                response = requests.get(test_url, timeout=5)
                if response.status_code == 200:
                    finding = {
                        'type': 'exposed_endpoint',
                        'url': test_url,
                        'status_code': response.status_code,
                        'content_length': len(response.content),
                        'severity': 'medium' if path in ['/admin', '/.git'] else 'low'
                    }
                    self.website_map['security_findings'].append(finding)
            except:
                continue
        
        # Analyze security headers for all pages
        for page_url in self.website_map['pages']:
            headers = self.website_map['pages'][page_url].get('security_headers', {})
            missing_headers = []
            
            important_headers = [
                'X-Frame-Options',
                'X-Content-Type-Options',
                'X-XSS-Protection',
                'Strict-Transport-Security',
                'Content-Security-Policy'
            ]
            
            for header in important_headers:
                if header not in headers or headers[header] == 'Not Present':
                    missing_headers.append(header)
            
            if missing_headers:
                finding = {
                    'type': 'missing_security_headers',
                    'url': page_url,
                    'missing_headers': missing_headers,
                    'severity': 'medium'
                }
                self.website_map['security_findings'].append(finding)
    
    def _identify_testable_areas(self):
        """Identify and categorize all testable areas"""
        logging.info("Identifying testable areas...")
        
        # Form testing areas
        for form in self.website_map['forms']:
            testable_area = {
                'type': 'form_testing',
                'priority': 'high',
                'area': f"Form on {form['page_url']}",
                'description': f"Test form with {len(form['fields'])} fields",
                'test_types': ['functional', 'validation', 'security'],
                'complexity': 'medium' if len(form['fields']) > 5 else 'low',
                'data': form
            }
            self.website_map['testable_areas'].append(testable_area)
        
        # API testing areas
        for endpoint in self.website_map['api_endpoints']:
            testable_area = {
                'type': 'api_testing',
                'priority': 'high',
                'area': f"API Endpoint: {endpoint}",
                'description': f"Test API endpoint functionality and security",
                'test_types': ['api', 'security', 'performance'],
                'complexity': 'medium',
                'data': {'endpoint': endpoint}
            }
            self.website_map['testable_areas'].append(testable_area)
        
        # Navigation testing
        if len(self.website_map['pages']) > 1:
            testable_area = {
                'type': 'navigation_testing',
                'priority': 'medium',
                'area': f"Website Navigation ({len(self.website_map['pages'])} pages)",
                'description': "Test navigation flows and page accessibility",
                'test_types': ['functional', 'accessibility'],
                'complexity': 'low',
                'data': {'pages': list(self.website_map['pages'].keys())}
            }
            self.website_map['testable_areas'].append(testable_area)
        
        # Dynamic content testing
        if self.website_map['dynamic_content_areas']:
            testable_area = {
                'type': 'dynamic_content_testing',
                'priority': 'medium',
                'area': f"Dynamic Content ({len(self.website_map['dynamic_content_areas'])} areas)",
                'description': "Test dynamic loading and AJAX functionality",
                'test_types': ['functional', 'performance'],
                'complexity': 'high',
                'data': {'dynamic_areas': self.website_map['dynamic_content_areas']}
            }
            self.website_map['testable_areas'].append(testable_area)
        
        # Interactive elements testing
        for element_type, elements in self.website_map['interactive_elements'].items():
            if elements:
                testable_area = {
                    'type': f'{element_type}_testing',
                    'priority': 'medium',
                    'area': f"{element_type.title()} Elements ({len(elements)} found)",
                    'description': f"Test {element_type} functionality and interactions",
                    'test_types': ['functional', 'accessibility'],
                    'complexity': 'low',
                    'data': {'elements': elements[:10]}  # Limit to first 10
                }
                self.website_map['testable_areas'].append(testable_area)
    
    def _compile_website_map(self) -> Dict[str, Any]:
        """Compile the final comprehensive website map"""
        return {
            'discovery_summary': {
                'total_pages': len(self.website_map['pages']),
                'total_api_endpoints': len(self.website_map['api_endpoints']),
                'total_forms': len(self.website_map['forms']),
                'total_interactive_elements': sum(len(elements) for elements in self.website_map['interactive_elements'].values()),
                'total_dynamic_areas': len(self.website_map['dynamic_content_areas']),
                'total_security_findings': len(self.website_map['security_findings']),
                'total_testable_areas': len(self.website_map['testable_areas'])
            },
            'pages': dict(list(self.website_map['pages'].items())[:20]),  # Limit output size
            'api_endpoints': list(self.website_map['api_endpoints']),
            'forms': self.website_map['forms'],
            'interactive_elements': self.website_map['interactive_elements'],
            'dynamic_content_areas': self.website_map['dynamic_content_areas'],
            'security_findings': self.website_map['security_findings'],
            'testable_areas': self.website_map['testable_areas'],
            'navigation_map': self._build_navigation_map()
        }
    
    def _generate_discovery_summary(self) -> Dict[str, Any]:
        """Generate a summary of the discovery process"""
        return {
            'pages_discovered': len(self.website_map['pages']),
            'api_endpoints_found': len(self.website_map['api_endpoints']),
            'forms_discovered': len(self.website_map['forms']),
            'interactive_elements_found': sum(len(elements) for elements in self.website_map['interactive_elements'].values()),
            'dynamic_content_areas': len(self.website_map['dynamic_content_areas']),
            'security_issues_found': len(self.website_map['security_findings']),
            'testable_areas_identified': len(self.website_map['testable_areas']),
            'complexity_assessment': self._assess_website_complexity(),
            'testing_recommendations': self._generate_testing_priority_matrix()
        }
    
    def _generate_testable_scenarios(self) -> List[Dict[str, Any]]:
        """Generate specific testable scenarios based on discoveries"""
        scenarios = []
        
        # High-priority scenarios
        scenarios.extend(self._generate_form_test_scenarios())
        scenarios.extend(self._generate_api_test_scenarios())
        scenarios.extend(self._generate_navigation_test_scenarios())
        scenarios.extend(self._generate_security_test_scenarios())
        scenarios.extend(self._generate_performance_test_scenarios())
        
        return scenarios
    
    # Helper methods for data extraction and analysis
    def _analyze_page_content(self, soup: BeautifulSoup, driver: webdriver) -> Dict[str, Any]:
        """Analyze page content structure"""
        return {
            'word_count': len(soup.get_text().split()),
            'heading_structure': {f'h{i}': len(soup.find_all(f'h{i}')) for i in range(1, 7)},
            'paragraph_count': len(soup.find_all('p')),
            'list_count': len(soup.find_all(['ul', 'ol'])),
            'table_count': len(soup.find_all('table')),
            'iframe_count': len(soup.find_all('iframe')),
            'video_count': len(soup.find_all('video')),
            'audio_count': len(soup.find_all('audio'))
        }
    
    def _extract_comprehensive_metadata(self, soup: BeautifulSoup) -> Dict[str, Any]:
        """Extract all metadata from the page"""
        metadata = {}
        
        # Meta tags
        for meta in soup.find_all('meta'):
            name = meta.get('name') or meta.get('property') or meta.get('http-equiv')
            content = meta.get('content')
            if name and content:
                metadata[name] = content
        
        # OpenGraph tags
        og_tags = {}
        for meta in soup.find_all('meta', property=lambda x: x and x.startswith('og:')):
            og_tags[meta.get('property')] = meta.get('content')
        metadata['open_graph'] = og_tags
        
        # Twitter Card tags
        twitter_tags = {}
        for meta in soup.find_all('meta', attrs={'name': lambda x: x and x.startswith('twitter:')}):
            twitter_tags[meta.get('name')] = meta.get('content')
        metadata['twitter_card'] = twitter_tags
        
        return metadata
    
    def _analyze_all_forms(self, driver: webdriver, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """Comprehensive form analysis"""
        forms = []
        form_elements = driver.find_elements(By.TAG_NAME, 'form')
        
        for i, form_element in enumerate(form_elements):
            form_data = {
                'form_index': i,
                'page_url': driver.current_url,
                'action': form_element.get_attribute('action') or '',
                'method': form_element.get_attribute('method') or 'GET',
                'enctype': form_element.get_attribute('enctype') or '',
                'fields': [],
                'validation_rules': [],
                'submit_buttons': [],
                'security_tokens': []
            }
            
            # Analyze all input elements
            inputs = form_element.find_elements(By.TAG_NAME, 'input')
            for input_elem in inputs:
                field_info = {
                    'name': input_elem.get_attribute('name'),
                    'type': input_elem.get_attribute('type'),
                    'id': input_elem.get_attribute('id'),
                    'required': input_elem.get_attribute('required') is not None,
                    'placeholder': input_elem.get_attribute('placeholder'),
                    'value': input_elem.get_attribute('value'),
                    'maxlength': input_elem.get_attribute('maxlength'),
                    'pattern': input_elem.get_attribute('pattern'),
                    'min': input_elem.get_attribute('min'),
                    'max': input_elem.get_attribute('max')
                }
                
                if field_info['type'] in ['submit', 'button']:
                    form_data['submit_buttons'].append(field_info)
                elif field_info['type'] == 'hidden' and 'token' in field_info['name'].lower():
                    form_data['security_tokens'].append(field_info)
                else:
                    form_data['fields'].append(field_info)
            
            # Analyze select elements
            selects = form_element.find_elements(By.TAG_NAME, 'select')
            for select_elem in selects:
                options = select_elem.find_elements(By.TAG_NAME, 'option')
                field_info = {
                    'name': select_elem.get_attribute('name'),
                    'type': 'select',
                    'id': select_elem.get_attribute('id'),
                    'required': select_elem.get_attribute('required') is not None,
                    'multiple': select_elem.get_attribute('multiple') is not None,
                    'options': [{'value': opt.get_attribute('value'), 'text': opt.text} for opt in options]
                }
                form_data['fields'].append(field_info)
            
            # Analyze textarea elements
            textareas = form_element.find_elements(By.TAG_NAME, 'textarea')
            for textarea_elem in textareas:
                field_info = {
                    'name': textarea_elem.get_attribute('name'),
                    'type': 'textarea',
                    'id': textarea_elem.get_attribute('id'),
                    'required': textarea_elem.get_attribute('required') is not None,
                    'placeholder': textarea_elem.get_attribute('placeholder'),
                    'maxlength': textarea_elem.get_attribute('maxlength'),
                    'rows': textarea_elem.get_attribute('rows'),
                    'cols': textarea_elem.get_attribute('cols')
                }
                form_data['fields'].append(field_info)
            
            forms.append(form_data)
            
            # Store in main website map
            self.website_map['forms'].append(form_data)
        
        return forms
    
    def _initialize_enhanced_driver(self) -> webdriver:
        """Initialize enhanced Chrome driver with additional capabilities"""
        options = webdriver.ChromeOptions()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('--enable-logging')
        options.add_argument('--log-level=0')
        options.add_experimental_option('useAutomationExtension', False)
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        
        # Enable performance logging
        options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
        
        try:
            driver = webdriver.Chrome(
                service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
                options=options
            )
            
            # Set implicit wait
            driver.implicitly_wait(10)
            
            return driver
        except Exception as e:
            logging.error(f"Failed to initialize enhanced driver: {str(e)}")
            raise
    
    def _get_default_discovery_config(self) -> Dict[str, bool]:
        """Get default discovery configuration"""
        return {
            'deep_crawl': True,
            'api_discovery': True,
            'dynamic_analysis': True,
            'interactive_discovery': True,
            'security_scanning': True,
            'performance_analysis': True,
            'accessibility_check': True,
            'seo_analysis': True,
            'probe_common_paths': True,
            'monitor_network': True,
            'analyze_javascript': True
        }
    
    # Additional helper methods would be implemented here for:
    # - URL normalization and validation
    # - Element selector generation
    # - Security header analysis
    # - Performance metrics collection
    # - Accessibility scoring
    # - SEO analysis
    # - Test scenario generation
    # - Navigation map building
    # - Complexity assessment
    
    async def _trigger_page_interactions(self, driver: webdriver):
        """Trigger common page interactions to discover dynamic content"""
        try:
            # Scroll down to trigger lazy loading
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            await asyncio.sleep(1)
            
            # Click on common interactive elements
            clickable_elements = driver.find_elements(By.CSS_SELECTOR, 
                'button, [role="button"], .btn, [data-toggle], [onclick]')
            
            for element in clickable_elements[:3]:  # Limit to first 3
                try:
                    if element.is_displayed() and element.is_enabled():
                        driver.execute_script("arguments[0].click();", element)
                        await asyncio.sleep(0.5)
                except:
                    continue
                    
        except Exception as e:
            logging.warning(f"Page interaction triggering failed: {str(e)}")
    
    def _is_valid_api_endpoint(self, url: str) -> bool:
        """Check if URL is a valid API endpoint"""
        api_indicators = [
            '/api/', '/rest/', '/graphql', '/json', '/xml',
            'api.', 'rest.', 'service.', 'data.',
            '/v1/', '/v2/', '/v3/', '/oauth/', '/auth/'
        ]
        return any(indicator in url.lower() for indicator in api_indicators)
    
    def _is_api_request(self, url: str) -> bool:
        """Check if request is an API call"""
        return (self._is_valid_api_endpoint(url) or 
                any(ext in url.lower() for ext in ['.json', '.xml', '.api']))
    
    def _normalize_url(self, url: str, base_url: str) -> str:
        """Normalize URL relative to base URL"""
        return urljoin(base_url, url)
    
    def _is_crawlable_url(self, url: str, base_url: str) -> bool:
        """Check if URL should be crawled"""
        if not url or url.startswith('#') or url.startswith('mailto:') or url.startswith('tel:'):
            return False
        
        parsed_url = urlparse(url)
        base_parsed = urlparse(base_url)
        
        # Same domain check
        if parsed_url.netloc and parsed_url.netloc != base_parsed.netloc:
            return False
        
        # Skip certain file types
        skip_extensions = ['.pdf', '.doc', '.zip', '.exe', '.dmg', '.jpg', '.png', '.gif', '.css', '.js']
        if any(url.lower().endswith(ext) for ext in skip_extensions):
            return False
        
        return True
    
    def _extract_all_urls(self, page_analysis: Dict[str, Any], current_url: str) -> List[str]:
        """Extract all URLs from page analysis"""
        urls = []
        
        # From links
        for link in page_analysis.get('links', []):
            if isinstance(link, dict) and 'href' in link:
                urls.append(self._normalize_url(link['href'], current_url))
            elif isinstance(link, str):
                urls.append(self._normalize_url(link, current_url))
        
        # From forms
        for form in page_analysis.get('forms', []):
            if form.get('action'):
                urls.append(self._normalize_url(form['action'], current_url))
        
        return urls
