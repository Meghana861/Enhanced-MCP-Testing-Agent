"""
Comprehensive Website Analyzer using Playwright
Deep crawls websites to discover all testable elements, API endpoints, and interactive components
"""
import asyncio
import json
import re
from datetime import datetime
from typing import Dict, List, Any, Optional, Set
from urllib.parse import urljoin, urlparse
from playwright.async_api import async_playwright, Page, Browser, BrowserContext
import time

class ComprehensiveWebsiteAnalyzer:
    """
    Advanced website analyzer using Playwright for deep discovery
    Finds forms, links, API endpoints, dynamic content, and interactive elements
    """
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        self.headless = headless
        self.timeout = timeout
        self.discovered_urls = set()
        self.api_endpoints = set()
        self.forms = []
        self.interactive_elements = {}
        self.dynamic_content_areas = []
        self.analysis_results = {}
        
    async def analyze_website(self, base_url: str, max_pages: int = 10) -> Dict[str, Any]:
        """
        Perform comprehensive website analysis
        Args:
            base_url: The website URL to analyze
            max_pages: Maximum number of pages to crawl
        Returns:
            Complete website map with all discovered elements
        """
        import logging
        logger = logging.getLogger("website_analyzer")
        start_time = time.time()
        logger.info(f"Starting analysis for {base_url}")
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            try:
                # Initialize analysis results
                self.analysis_results = {
                    'base_url': base_url,
                    'analysis_timestamp': datetime.now().isoformat(),
                    'pages': {},
                    'forms': [],
                    'api_endpoints': list(self.api_endpoints),
                    'interactive_elements': {},
                    'dynamic_content_areas': [],
                    'navigation_structure': {},
                    'technology_stack': {},
                    'security_features': {},
                    'performance_metrics': {},
                    'accessibility_features': {},
                    'discovery_summary': {}
                }
                # Start with the base page
                page = await context.new_page()
                logger.info("Setting up network monitoring...")
                await self._setup_network_monitoring(page)
                logger.info(f"Analyzing main page: {base_url}")
                await self._analyze_page(page, base_url, is_main_page=True, logger=logger)
                # Discover and analyze additional pages
                pages_analyzed = 1
                urls_to_analyze = list(self.discovered_urls)[:max_pages-1]
                for url in urls_to_analyze:
                    if pages_analyzed >= max_pages:
                        break
                    try:
                        logger.info(f"Analyzing additional page: {url}")
                        await self._analyze_page(page, url, logger=logger)
                        pages_analyzed += 1
                        await asyncio.sleep(1)  # Rate limiting
                    except Exception as e:
                        logger.error(f"Error analyzing {url}: {str(e)}")
                        continue
                logger.info("Compiling discovery summary...")
                self._compile_discovery_summary()
                analysis_duration = time.time() - start_time
                self.analysis_results['analysis_duration'] = analysis_duration
                logger.info(f"Analysis complete for {base_url} in {analysis_duration:.2f} seconds")
                await browser.close()
                return self.analysis_results
            except Exception as e:
                await browser.close()
                raise Exception(f"Website analysis failed: {str(e)}")
    
    async def _analyze_page(self, page: Page, url: str, is_main_page: bool = False, logger=None):
        """Analyze a single page comprehensively"""
        try:
            if logger:
                logger.info(f"🔍 Analyzing page: {url}")
            
            # Navigate to page
            response = await page.goto(url, wait_until='networkidle', timeout=self.timeout)
            if not response or response.status >= 400:
                if logger:
                    logger.warning(f"⚠️ Failed to load {url}: Status {response.status if response else 'No response'}")
                return
            # Wait for dynamic content to load
            if logger:
                logger.info(f"Waiting for dynamic content on {url}")
            await page.wait_for_timeout(2000)
            
            page_data = {
                'url': url,
                'title': await page.title(),
                'status_code': response.status,
                'load_time': 0,  # Will be calculated
                'forms': [],
                'links': [],
                'interactive_elements': {},
                'api_calls': [],
                'dynamic_content': [],
                'meta_data': {},
                'technology_indicators': []
            }
            
            if logger:
                logger.info(f"Extracting metadata for {url}")
            page_data['meta_data'] = await self._extract_metadata(page)
            if logger:
                logger.info(f"Discovering forms on {url}")
            forms = await self._discover_forms(page, url)
            page_data['forms'] = forms
            self.forms.extend(forms)
            if is_main_page:
                if logger:
                    logger.info(f"Discovering links on {url}")
                links = await self._discover_links(page, url)
                page_data['links'] = links
            if logger:
                logger.info(f"Discovering interactive elements on {url}")
            interactive_elements = await self._discover_interactive_elements(page)
            page_data['interactive_elements'] = interactive_elements
            if logger:
                logger.info(f"Discovering dynamic content on {url}")
            dynamic_areas = await self._discover_dynamic_content(page)
            page_data['dynamic_content'] = dynamic_areas
            self.dynamic_content_areas.extend(dynamic_areas)
            if logger:
                logger.info(f"Detecting technologies on {url}")
            tech_indicators = await self._detect_technologies(page)
            page_data['technology_indicators'] = tech_indicators
            self.analysis_results['pages'][url] = page_data
            
        except Exception as e:
            if logger:
                logger.error(f"❌ Error analyzing page {url}: {str(e)}")
    
    async def _setup_network_monitoring(self, page: Page):
        """Setup network monitoring to capture API calls"""
        def handle_request(request):
            # Capture potential API endpoints
            if any(pattern in request.url for pattern in ['/api/', '/v1/', '/v2/', '/graphql', '.json']):
                self.api_endpoints.add(request.url)
        
        def handle_response(response):
            # Capture API responses
            if any(pattern in response.url for pattern in ['/api/', '/v1/', '/v2/', '/graphql', '.json']):
                self.api_endpoints.add(response.url)
        
        page.on('request', handle_request)
        page.on('response', handle_response)
    
    async def _extract_metadata(self, page: Page) -> Dict[str, Any]:
        """Extract page metadata"""
        try:
            metadata = {}
            
            # Basic meta tags
            meta_tags = await page.query_selector_all('meta')
            for meta in meta_tags:
                name = await meta.get_attribute('name')
                content = await meta.get_attribute('content')
                if name and content:
                    metadata[name] = content
            
            # Title and description
            metadata['title'] = await page.title()
            
            # Check for common frameworks/libraries
            scripts = await page.query_selector_all('script[src]')
            script_sources = []
            for script in scripts:
                src = await script.get_attribute('src')
                if src:
                    script_sources.append(src)
            metadata['script_sources'] = script_sources
            
            return metadata
        except Exception as e:
            return {'error': str(e)}
    
    async def _discover_forms(self, page: Page, base_url: str) -> List[Dict[str, Any]]:
        """Discover and analyze all forms on the page"""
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
                    'submit_buttons': []
                }
                
                # Make action URL absolute
                if form_data['action']:
                    form_data['action'] = urljoin(base_url, form_data['action'])
                
                # Find all input fields
                inputs = await form.query_selector_all('input, select, textarea')
                for input_elem in inputs:
                    field_data = {
                        'type': await input_elem.get_attribute('type') or 'text',
                        'name': await input_elem.get_attribute('name') or '',
                        'id': await input_elem.get_attribute('id') or '',
                        'placeholder': await input_elem.get_attribute('placeholder') or '',
                        'required': await input_elem.get_attribute('required') is not None,
                        'max_length': await input_elem.get_attribute('maxlength'),
                        'pattern': await input_elem.get_attribute('pattern'),
                        'tag_name': await input_elem.evaluate('el => el.tagName.toLowerCase()')
                    }
                    
                    if field_data['type'] != 'submit':
                        form_data['fields'].append(field_data)
                    else:
                        form_data['submit_buttons'].append(field_data)
                
                forms.append(form_data)
            
            return forms
        except Exception as e:
            print(f"Error discovering forms: {str(e)}")
            return []
    
    async def _discover_links(self, page: Page, base_url: str) -> List[str]:
        """Discover internal links for crawling"""
        try:
            links = await page.query_selector_all('a[href]')
            discovered_links = []
            base_domain = urlparse(base_url).netloc
            
            for link in links:
                href = await link.get_attribute('href')
                if href:
                    # Make URL absolute
                    absolute_url = urljoin(base_url, href)
                    parsed_url = urlparse(absolute_url)
                    
                    # Only add internal links
                    if (parsed_url.netloc == base_domain and 
                        absolute_url not in self.discovered_urls and
                        not any(ext in absolute_url.lower() for ext in ['.pdf', '.jpg', '.png', '.gif', '.zip'])):
                        
                        self.discovered_urls.add(absolute_url)
                        discovered_links.append(absolute_url)
            
            return discovered_links[:20]  # Limit to first 20 links
        except Exception as e:
            print(f"Error discovering links: {str(e)}")
            return []
    
    async def _discover_interactive_elements(self, page: Page) -> Dict[str, List[Dict[str, Any]]]:
        """Discover interactive elements like buttons, dropdowns, etc."""
        try:
            interactive_elements = {
                'buttons': [],
                'dropdowns': [],
                'checkboxes': [],
                'radio_buttons': [],
                'file_uploads': [],
                'date_pickers': [],
                'sliders': []
            }
            
            # Buttons
            buttons = await page.query_selector_all('button, input[type="button"], input[type="submit"]')
            for button in buttons:
                button_data = {
                    'text': await button.inner_text() or await button.get_attribute('value') or '',
                    'type': await button.get_attribute('type') or 'button',
                    'id': await button.get_attribute('id') or '',
                    'class': await button.get_attribute('class') or ''
                }
                interactive_elements['buttons'].append(button_data)
            
            # Dropdowns
            selects = await page.query_selector_all('select')
            for select in selects:
                options = await select.query_selector_all('option')
                option_values = []
                for option in options:
                    value = await option.get_attribute('value')
                    text = await option.inner_text()
                    option_values.append({'value': value, 'text': text})
                
                dropdown_data = {
                    'name': await select.get_attribute('name') or '',
                    'id': await select.get_attribute('id') or '',
                    'options': option_values
                }
                interactive_elements['dropdowns'].append(dropdown_data)
            
            # Checkboxes and radio buttons
            checkboxes = await page.query_selector_all('input[type="checkbox"]')
            for checkbox in checkboxes:
                checkbox_data = {
                    'name': await checkbox.get_attribute('name') or '',
                    'value': await checkbox.get_attribute('value') or '',
                    'checked': await checkbox.is_checked()
                }
                interactive_elements['checkboxes'].append(checkbox_data)
            
            radio_buttons = await page.query_selector_all('input[type="radio"]')
            for radio in radio_buttons:
                radio_data = {
                    'name': await radio.get_attribute('name') or '',
                    'value': await radio.get_attribute('value') or '',
                    'checked': await radio.is_checked()
                }
                interactive_elements['radio_buttons'].append(radio_data)
            
            return interactive_elements
        except Exception as e:
            print(f"Error discovering interactive elements: {str(e)}")
            return {}
    
    async def _discover_dynamic_content(self, page: Page) -> List[Dict[str, Any]]:
        """Discover areas with dynamic content"""
        try:
            dynamic_areas = []
            
            # Look for common dynamic content indicators
            dynamic_selectors = [
                '[data-testid]', '[data-cy]', '[id*="dynamic"]', 
                '[class*="loading"]', '[class*="spinner"]',
                '.carousel', '.slider', '.tabs', '.accordion'
            ]
            
            for selector in dynamic_selectors:
                elements = await page.query_selector_all(selector)
                for element in elements:
                    area_data = {
                        'selector': selector,
                        'type': 'dynamic_content',
                        'attributes': {}
                    }
                    
                    # Get relevant attributes
                    for attr in ['id', 'class', 'data-testid', 'data-cy']:
                        value = await element.get_attribute(attr)
                        if value:
                            area_data['attributes'][attr] = value
                    
                    dynamic_areas.append(area_data)
            
            return dynamic_areas
        except Exception as e:
            print(f"Error discovering dynamic content: {str(e)}")
            return []
    
    async def _detect_technologies(self, page: Page) -> List[str]:
        """Detect technologies used on the website"""
        try:
            technologies = []
            
            # Check for common frameworks in script sources
            scripts = await page.query_selector_all('script[src]')
            for script in scripts:
                src = await script.get_attribute('src')
                if src:
                    if 'react' in src.lower():
                        technologies.append('React')
                    elif 'angular' in src.lower():
                        technologies.append('Angular')
                    elif 'vue' in src.lower():
                        technologies.append('Vue.js')
                    elif 'jquery' in src.lower():
                        technologies.append('jQuery')
                    elif 'bootstrap' in src.lower():
                        technologies.append('Bootstrap')
            
            # Check for meta tags indicating frameworks
            generator_meta = await page.query_selector('meta[name="generator"]')
            if generator_meta:
                content = await generator_meta.get_attribute('content')
                if content:
                    technologies.append(f"Generated by: {content}")
            
            return list(set(technologies))
        except Exception as e:
            print(f"Error detecting technologies: {str(e)}")
            return []
    
    def _compile_discovery_summary(self):
        """Compile a summary of all discoveries"""
        summary = {
            'total_pages_analyzed': len(self.analysis_results['pages']),
            'total_forms_found': len(self.forms),
            'total_api_endpoints': len(self.api_endpoints),
            'interactive_elements_count': sum(
                len(elements) for elements in self.interactive_elements.values()
            ),
            'dynamic_content_areas': len(self.dynamic_content_areas),
            'testable_areas': []
        }
        
        # Identify testable areas
        testable_areas = []
        
        # Forms are always testable
        for form in self.forms:
            testable_areas.append({
                'type': 'form',
                'description': f"Form with {len(form['fields'])} fields",
                'test_types': ['functional', 'validation', 'security'],
                'priority': 'high'
            })
        
        # API endpoints are testable
        for endpoint in self.api_endpoints:
            testable_areas.append({
                'type': 'api',
                'description': f"API endpoint: {endpoint}",
                'test_types': ['api', 'performance', 'security'],
                'priority': 'medium'
            })
        
        # Interactive elements are testable
        for element_type, elements in self.interactive_elements.items():
            if elements:
                testable_areas.append({
                    'type': 'interactive',
                    'description': f"{len(elements)} {element_type}",
                    'test_types': ['functional', 'ui'],
                    'priority': 'medium'
                })
        
        summary['testable_areas'] = testable_areas
        self.analysis_results['discovery_summary'] = summary
        
        # Update analysis results with discovered data
        self.analysis_results['api_endpoints'] = list(self.api_endpoints)
        self.analysis_results['forms'] = self.forms
        self.analysis_results['dynamic_content_areas'] = self.dynamic_content_areas
        
        print(f"🎯 Discovery Summary:")
        print(f"   📄 Pages analyzed: {summary['total_pages_analyzed']}")
        print(f"   📝 Forms found: {summary['total_forms_found']}")
        print(f"   🔗 API endpoints: {summary['total_api_endpoints']}")
        print(f"   🎮 Interactive elements: {summary['interactive_elements_count']}")
# Global instance for easy importing
comprehensive_analyzer = ComprehensiveWebsiteAnalyzer()