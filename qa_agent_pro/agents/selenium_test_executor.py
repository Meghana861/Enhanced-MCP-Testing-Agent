"""
Selenium Test Executor Agent
Executes generated test cases using Selenium WebDriver with enhanced features
"""
import os
import json
import time
import traceback
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.common.exceptions import (
    TimeoutException, 
    NoSuchElementException, 
    ElementNotInteractableException,
    StaleElementReferenceException,
    WebDriverException
)
import base64
import uuid
from PIL import Image, ImageDraw, ImageFont
import io

@dataclass
class TestResult:
    """Test execution result data class"""
    test_id: str
    test_name: str
    status: str  # 'passed', 'failed', 'skipped', 'error'
    execution_time: float
    error_message: Optional[str] = None
    screenshot_path: Optional[str] = None
    steps_executed: List[Dict] = None
    assertions: List[Dict] = None
    performance_metrics: Dict = None

class SeleniumTestExecutor:
    """
    Enhanced Selenium test executor with healing capabilities and comprehensive reporting
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the Selenium test executor
        
        Args:
            config: Configuration dictionary for the executor
        """
        self.config = config or self._get_default_config()
        self.driver = None
        self.wait = None
        self.results = []
        self.screenshots_dir = self.config.get('screenshots_dir', 'test_screenshots')
        self.reports_dir = self.config.get('reports_dir', 'test_reports')
        self.current_test_id = None
        self.healing_enabled = self.config.get('healing_enabled', True)
        self.element_locator_strategies = [
            (By.ID, 'id'),
            (By.NAME, 'name'),
            (By.CLASS_NAME, 'class'),
            (By.TAG_NAME, 'tag'),
            (By.CSS_SELECTOR, 'css'),
            (By.XPATH, 'xpath'),
            (By.LINK_TEXT, 'link_text'),
            (By.PARTIAL_LINK_TEXT, 'partial_link_text')
        ]
        
        # Ensure directories exist
        os.makedirs(self.screenshots_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'browser': 'chrome',
            'headless': False,
            'implicit_wait': 10,
            'page_load_timeout': 30,
            'script_timeout': 30,
            'window_size': (1920, 1080),
            'healing_enabled': True,
            'screenshot_on_failure': True,
            'screenshot_on_success': False,
            'performance_monitoring': True,
            'screenshots_dir': 'test_screenshots',
            'reports_dir': 'test_reports'
        }
    
    def setup_driver(self) -> None:
        """Setup and configure the WebDriver"""
        try:
            browser = self.config.get('browser', 'chrome').lower()
            
            if browser == 'chrome':
                options = ChromeOptions()
                if self.config.get('headless'):
                    options.add_argument('--headless')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-gpu')
                options.add_argument(f'--window-size={self.config["window_size"][0]},{self.config["window_size"][1]}')
                self.driver = webdriver.Chrome(options=options)
                
            elif browser == 'firefox':
                options = FirefoxOptions()
                if self.config.get('headless'):
                    options.add_argument('--headless')
                self.driver = webdriver.Firefox(options=options)
                
            else:
                raise ValueError(f"Unsupported browser: {browser}")
            
            # Configure timeouts
            self.driver.implicitly_wait(self.config.get('implicit_wait', 10))
            self.driver.set_page_load_timeout(self.config.get('page_load_timeout', 30))
            self.driver.set_script_timeout(self.config.get('script_timeout', 30))
            
            # Set window size
            window_size = self.config.get('window_size', (1920, 1080))
            self.driver.set_window_size(*window_size)
            
            self.wait = WebDriverWait(self.driver, 10)
            
        except Exception as e:
            raise Exception(f"Failed to setup WebDriver: {str(e)}")
    
    def execute_test_suite(self, test_cases: List[Dict[str, Any]], base_url: str) -> Dict[str, Any]:
        """
        Execute a complete test suite
        
        Args:
            test_cases: List of test case dictionaries
            base_url: Base URL for testing
            
        Returns:
            Test execution summary
        """
        if not self.driver:
            self.setup_driver()
        
        execution_start = datetime.now()
        suite_results = {
            'suite_id': str(uuid.uuid4()),
            'execution_start': execution_start.isoformat(),
            'base_url': base_url,
            'total_tests': len(test_cases),
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'errors': 0,
            'execution_time': 0,
            'test_results': []
        }
        
        try:
            for i, test_case in enumerate(test_cases, 1):
                print(f"Executing test {i}/{len(test_cases)}: {test_case.get('name', 'Unnamed Test')}")
                
                result = self.execute_single_test(test_case, base_url)
                suite_results['test_results'].append(result.__dict__)
                
                # Update counters
                if result.status == 'passed':
                    suite_results['passed'] += 1
                elif result.status == 'failed':
                    suite_results['failed'] += 1
                elif result.status == 'skipped':
                    suite_results['skipped'] += 1
                else:
                    suite_results['errors'] += 1
                
                # Small delay between tests
                time.sleep(1)
        
        except KeyboardInterrupt:
            print("Test execution interrupted by user")
        except Exception as e:
            print(f"Test suite execution error: {str(e)}")
        
        finally:
            execution_end = datetime.now()
            suite_results['execution_end'] = execution_end.isoformat()
            suite_results['execution_time'] = (execution_end - execution_start).total_seconds()
            
            # Generate comprehensive report
            self._generate_test_report(suite_results)
        
        return suite_results
    
    def execute_single_test(self, test_case: Dict[str, Any], base_url: str) -> TestResult:
        """
        Execute a single test case
        
        Args:
            test_case: Test case dictionary
            base_url: Base URL for testing
            
        Returns:
            TestResult object
        """
        self.current_test_id = test_case.get('id', str(uuid.uuid4()))
        test_name = test_case.get('name', 'Unnamed Test')
        
        start_time = time.time()
        
        result = TestResult(
            test_id=self.current_test_id,
            test_name=test_name,
            status='error',
            execution_time=0,
            steps_executed=[],
            assertions=[],
            performance_metrics={}
        )
        
        try:
            # Navigate to test URL
            test_url = test_case.get('url', base_url)
            if not test_url.startswith('http'):
                test_url = f"{base_url.rstrip('/')}/{test_url.lstrip('/')}"
            
            self.driver.get(test_url)
            
            # Wait for page load
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            # Execute test steps
            steps = test_case.get('steps', [])
            for step_index, step in enumerate(steps):
                try:
                    step_result = self._execute_test_step(step, step_index)
                    result.steps_executed.append(step_result)
                    
                    if not step_result['success']:
                        result.status = 'failed'
                        result.error_message = step_result.get('error', 'Step execution failed')
                        break
                        
                except Exception as step_error:
                    result.steps_executed.append({
                        'step': step_index,
                        'action': step.get('action', 'unknown'),
                        'success': False,
                        'error': str(step_error)
                    })
                    result.status = 'failed'
                    result.error_message = f"Step {step_index} failed: {str(step_error)}"
                    break
            
            # Execute assertions if all steps passed
            if result.status != 'failed':
                assertions = test_case.get('assertions', [])
                all_assertions_passed = True
                
                for assertion in assertions:
                    assertion_result = self._execute_assertion(assertion)
                    result.assertions.append(assertion_result)
                    
                    if not assertion_result['passed']:
                        all_assertions_passed = False
                        result.status = 'failed'
                        result.error_message = assertion_result.get('error', 'Assertion failed')
                
                if all_assertions_passed and result.status != 'failed':
                    result.status = 'passed'
            
            # Collect performance metrics
            if self.config.get('performance_monitoring'):
                result.performance_metrics = self._collect_performance_metrics()
            
            # Take screenshot based on configuration
            should_screenshot = (
                (result.status == 'failed' and self.config.get('screenshot_on_failure')) or
                (result.status == 'passed' and self.config.get('screenshot_on_success'))
            )
            
            if should_screenshot:
                result.screenshot_path = self._take_screenshot(test_name, result.status)
        
        except Exception as e:
            result.status = 'error'
            result.error_message = str(e)
            if self.config.get('screenshot_on_failure'):
                result.screenshot_path = self._take_screenshot(test_name, 'error')
        
        finally:
            result.execution_time = time.time() - start_time
        
        return result
    
    def _execute_test_step(self, step: Dict[str, Any], step_index: int) -> Dict[str, Any]:
        """
        Execute a single test step
        
        Args:
            step: Step dictionary containing action and parameters
            step_index: Index of the step
            
        Returns:
            Step execution result
        """
        action = step.get('action', '').lower()
        step_result = {
            'step': step_index,
            'action': action,
            'success': False,
            'element_found': False,
            'healing_attempted': False
        }
        
        try:
            if action == 'click':
                element = self._find_element_with_healing(step.get('selector', {}))
                if element:
                    step_result['element_found'] = True
                    self._safe_click(element)
                    step_result['success'] = True
                    
            elif action == 'type' or action == 'input':
                element = self._find_element_with_healing(step.get('selector', {}))
                if element:
                    step_result['element_found'] = True
                    text = step.get('text', step.get('value', ''))
                    element.clear()
                    element.send_keys(text)
                    step_result['success'] = True
                    step_result['text_entered'] = text
                    
            elif action == 'select':
                element = self._find_element_with_healing(step.get('selector', {}))
                if element:
                    step_result['element_found'] = True
                    value = step.get('value', '')
                    if element.tag_name.lower() == 'select':
                        from selenium.webdriver.support.ui import Select
                        select = Select(element)
                        try:
                            select.select_by_value(value)
                        except:
                            select.select_by_visible_text(value)
                        step_result['success'] = True
                    
            elif action == 'wait':
                duration = step.get('duration', 1)
                time.sleep(duration)
                step_result['success'] = True
                step_result['wait_duration'] = duration
                
            elif action == 'navigate':
                url = step.get('url', '')
                self.driver.get(url)
                step_result['success'] = True
                step_result['url'] = url
                
            elif action == 'scroll':
                self._perform_scroll(step)
                step_result['success'] = True
                
            elif action == 'hover':
                element = self._find_element_with_healing(step.get('selector', {}))
                if element:
                    step_result['element_found'] = True
                    ActionChains(self.driver).move_to_element(element).perform()
                    step_result['success'] = True
            
            else:
                step_result['error'] = f"Unknown action: {action}"
        
        except Exception as e:
            step_result['error'] = str(e)
            step_result['traceback'] = traceback.format_exc()
        
        return step_result
    
    def _execute_assertion(self, assertion: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a test assertion
        
        Args:
            assertion: Assertion dictionary
            
        Returns:
            Assertion result
        """
        assertion_type = assertion.get('type', '').lower()
        assertion_result = {
            'type': assertion_type,
            'passed': False,
            'expected': assertion.get('expected'),
            'actual': None
        }
        
        try:
            if assertion_type == 'title_contains':
                expected = assertion.get('expected', '')
                actual = self.driver.title
                assertion_result['actual'] = actual
                assertion_result['passed'] = expected in actual
                
            elif assertion_type == 'url_contains':
                expected = assertion.get('expected', '')
                actual = self.driver.current_url
                assertion_result['actual'] = actual
                assertion_result['passed'] = expected in actual
                
            elif assertion_type == 'element_exists':
                selector = assertion.get('selector', {})
                element = self._find_element_with_healing(selector)
                assertion_result['passed'] = element is not None
                assertion_result['actual'] = element is not None
                
            elif assertion_type == 'element_visible':
                selector = assertion.get('selector', {})
                element = self._find_element_with_healing(selector)
                if element:
                    assertion_result['passed'] = element.is_displayed()
                    assertion_result['actual'] = element.is_displayed()
                else:
                    assertion_result['passed'] = False
                    assertion_result['actual'] = False
                    
            elif assertion_type == 'element_text':
                selector = assertion.get('selector', {})
                expected = assertion.get('expected', '')
                element = self._find_element_with_healing(selector)
                if element:
                    actual = element.text
                    assertion_result['actual'] = actual
                    assertion_result['passed'] = expected == actual or expected in actual
                    
            elif assertion_type == 'page_contains_text':
                expected = assertion.get('expected', '')
                actual = self.driver.page_source
                assertion_result['actual'] = f"Page content (length: {len(actual)})"
                assertion_result['passed'] = expected in actual
            
            else:
                assertion_result['error'] = f"Unknown assertion type: {assertion_type}"
        
        except Exception as e:
            assertion_result['error'] = str(e)
            assertion_result['passed'] = False
        
        return assertion_result
    
    def _find_element_with_healing(self, selector: Dict[str, str], timeout: int = 10) -> Optional[Any]:
        """
        Find element with self-healing capabilities
        
        Args:
            selector: Element selector dictionary
            timeout: Timeout in seconds
            
        Returns:
            WebElement or None
        """
        # Try primary selector first
        primary_by = selector.get('by', '').lower()
        primary_value = selector.get('value', '')
        
        if primary_by and primary_value:
            try:
                by_method = self._get_by_method(primary_by)
                if by_method:
                    element = WebDriverWait(self.driver, timeout).until(
                        EC.presence_of_element_located((by_method, primary_value))
                    )
                    return element
            except TimeoutException:
                pass
        
        # If healing is enabled, try alternative strategies
        if self.healing_enabled:
            return self._heal_element_locator(selector, timeout)
        
        return None
    
    def _heal_element_locator(self, original_selector: Dict[str, str], timeout: int = 5) -> Optional[Any]:
        """
        Attempt to heal broken element locators
        
        Args:
            original_selector: Original selector that failed
            timeout: Timeout for each healing attempt
            
        Returns:
            WebElement or None
        """
        healing_strategies = []
        
        # If we have text, try different text-based strategies
        if 'text' in original_selector:
            text = original_selector['text']
            healing_strategies.extend([
                (By.XPATH, f"//*[contains(text(), '{text}')]"),
                (By.PARTIAL_LINK_TEXT, text),
                (By.LINK_TEXT, text)
            ])
        
        # If we have an ID, try variations
        if original_selector.get('by') == 'id':
            original_id = original_selector.get('value', '')
            healing_strategies.extend([
                (By.CSS_SELECTOR, f"[id*='{original_id}']"),
                (By.XPATH, f"//*[contains(@id, '{original_id}')]"),
                (By.NAME, original_id)
            ])
        
        # If we have a class, try variations
        if original_selector.get('by') == 'class':
            original_class = original_selector.get('value', '')
            healing_strategies.extend([
                (By.CSS_SELECTOR, f"[class*='{original_class}']"),
                (By.XPATH, f"//*[contains(@class, '{original_class}')]")
            ])
        
        # Try common element types if we have a name or placeholder
        if 'name' in original_selector or 'placeholder' in original_selector:
            attr_value = original_selector.get('name', original_selector.get('placeholder', ''))
            healing_strategies.extend([
                (By.NAME, attr_value),
                (By.CSS_SELECTOR, f"[placeholder='{attr_value}']"),
                (By.CSS_SELECTOR, f"[name='{attr_value}']"),
                (By.XPATH, f"//input[@placeholder='{attr_value}']"),
                (By.XPATH, f"//input[@name='{attr_value}']")
            ])
        
        # Try each healing strategy
        for by_method, value in healing_strategies:
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((by_method, value))
                )
                print(f"Healed element locator: {by_method} = '{value}'")
                return element
            except TimeoutException:
                continue
        
        return None
    
    def _get_by_method(self, by_string: str):
        """Convert string to Selenium By method"""
        by_mapping = {
            'id': By.ID,
            'name': By.NAME,
            'class': By.CLASS_NAME,
            'css': By.CSS_SELECTOR,
            'xpath': By.XPATH,
            'tag': By.TAG_NAME,
            'link_text': By.LINK_TEXT,
            'partial_link_text': By.PARTIAL_LINK_TEXT
        }
        return by_mapping.get(by_string.lower())
    
    def _safe_click(self, element) -> None:
        """Safely click an element with multiple strategies"""
        try:
            # First try regular click
            element.click()
        except ElementNotInteractableException:
            # Try JavaScript click
            self.driver.execute_script("arguments[0].click();", element)
        except Exception:
            # Try ActionChains click
            ActionChains(self.driver).move_to_element(element).click().perform()
    
    def _perform_scroll(self, step: Dict[str, Any]) -> None:
        """Perform scroll action"""
        scroll_type = step.get('type', 'down')
        pixels = step.get('pixels', 300)
        
        if scroll_type == 'down':
            self.driver.execute_script(f"window.scrollBy(0, {pixels});")
        elif scroll_type == 'up':
            self.driver.execute_script(f"window.scrollBy(0, -{pixels});")
        elif scroll_type == 'top':
            self.driver.execute_script("window.scrollTo(0, 0);")
        elif scroll_type == 'bottom':
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    
    def _collect_performance_metrics(self) -> Dict[str, Any]:
        """Collect performance metrics from the browser"""
        try:
            # Get navigation timing
            navigation_timing = self.driver.execute_script("""
                return {
                    loadEventEnd: performance.timing.loadEventEnd,
                    navigationStart: performance.timing.navigationStart,
                    domContentLoaded: performance.timing.domContentLoadedEventEnd - performance.timing.navigationStart,
                    pageLoad: performance.timing.loadEventEnd - performance.timing.navigationStart
                };
            """)
            
            # Get page size information
            page_info = self.driver.execute_script("""
                return {
                    documentHeight: document.body.scrollHeight,
                    viewportHeight: window.innerHeight,
                    viewportWidth: window.innerWidth,
                    elementsCount: document.querySelectorAll('*').length
                };
            """)
            
            return {
                'navigation_timing': navigation_timing,
                'page_info': page_info,
                'url': self.driver.current_url,
                'timestamp': datetime.now().isoformat()
            }
        
        except Exception as e:
            return {'error': f"Failed to collect metrics: {str(e)}"}
    
    def _take_screenshot(self, test_name: str, status: str) -> str:
        """
        Take a screenshot and return the file path
        
        Args:
            test_name: Name of the test
            status: Test status (passed, failed, error)
            
        Returns:
            Screenshot file path
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{test_name}_{status}_{timestamp}.png"
            # Clean filename
            filename = "".join(c for c in filename if c.isalnum() or c in (' ', '.', '_')).rstrip()
            filepath = os.path.join(self.screenshots_dir, filename)
            
            # Take screenshot
            self.driver.save_screenshot(filepath)
            
            # Add annotation to screenshot
            self._annotate_screenshot(filepath, test_name, status)
            
            return filepath
        
        except Exception as e:
            print(f"Failed to take screenshot: {str(e)}")
            return None
    
    def _annotate_screenshot(self, filepath: str, test_name: str, status: str) -> None:
        """Add annotation to screenshot"""
        try:
            with Image.open(filepath) as img:
                draw = ImageDraw.Draw(img)
                
                # Try to load a font, fallback to default if not available
                try:
                    font = ImageFont.truetype("arial.ttf", 20)
                except:
                    font = ImageFont.load_default()
                
                # Add annotation
                text = f"Test: {test_name} | Status: {status.upper()} | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                
                # Calculate text size and position
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                # Draw background rectangle
                margin = 10
                rect_coords = [
                    (margin, margin),
                    (text_width + 2 * margin, text_height + 2 * margin)
                ]
                
                # Color based on status
                bg_color = {
                    'passed': (0, 255, 0, 180),  # Green
                    'failed': (255, 0, 0, 180),  # Red
                    'error': (255, 165, 0, 180)  # Orange
                }.get(status, (128, 128, 128, 180))  # Gray default
                
                # Create overlay for semi-transparent background
                overlay = Image.new('RGBA', img.size, (255, 255, 255, 0))
                overlay_draw = ImageDraw.Draw(overlay)
                overlay_draw.rectangle(rect_coords, fill=bg_color)
                
                # Composite the overlay onto the original image
                img = Image.alpha_composite(img.convert('RGBA'), overlay)
                draw = ImageDraw.Draw(img)
                
                # Draw text
                draw.text((margin + 5, margin + 5), text, font=font, fill='white')
                
                # Save annotated image
                img.convert('RGB').save(filepath)
        
        except Exception as e:
            print(f"Failed to annotate screenshot: {str(e)}")
    
    def _generate_test_report(self, suite_results: Dict[str, Any]) -> None:
        """
        Generate comprehensive test report
        
        Args:
            suite_results: Test suite execution results
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_filename = f"test_report_{timestamp}.json"
            report_path = os.path.join(self.reports_dir, report_filename)
            
            # Save JSON report
            with open(report_path, 'w') as f:
                json.dump(suite_results, f, indent=2, default=str)
            
            # Generate HTML report
            html_report_path = os.path.join(self.reports_dir, f"test_report_{timestamp}.html")
            self._generate_html_report(suite_results, html_report_path)
            
            print(f"Test reports generated:")
            print(f"  JSON: {report_path}")
            print(f"  HTML: {html_report_path}")
        
        except Exception as e:
            print(f"Failed to generate test report: {str(e)}")
    
    def _generate_html_report(self, suite_results: Dict[str, Any], filepath: str) -> None:
        """Generate HTML test report"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Test Execution Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .summary {{ display: flex; gap: 20px; margin: 20px 0; }}
                .metric {{ background-color: #fff; padding: 15px; border: 1px solid #ddd; border-radius: 5px; text-align: center; }}
                .passed {{ border-left: 5px solid #4CAF50; }}
                .failed {{ border-left: 5px solid #f44336; }}
                .error {{ border-left: 5px solid #ff9800; }}
                .test-result {{ margin: 10px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .test-steps {{ margin-top: 10px; }}
                .step {{ margin: 5px 0; padding: 5px; background-color: #f9f9f9; border-radius: 3px; }}
                .step.success {{ border-left: 3px solid #4CAF50; }}
                .step.failure {{ border-left: 3px solid #f44336; }}
                .screenshot {{ max-width: 200px; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Test Execution Report</h1>
                <p><strong>Suite ID:</strong> {suite_results.get('suite_id', 'N/A')}</p>
                <p><strong>Execution Time:</strong> {suite_results.get('execution_start', 'N/A')} - {suite_results.get('execution_end', 'N/A')}</p>
                <p><strong>Base URL:</strong> {suite_results.get('base_url', 'N/A')}</p>
                <p><strong>Total Duration:</strong> {suite_results.get('execution_time', 0):.2f} seconds</p>
            </div>
            
            <div class="summary">
                <div class="metric passed">
                    <h3>{suite_results.get('passed', 0)}</h3>
                    <p>Passed</p>
                </div>
                <div class="metric failed">
                    <h3>{suite_results.get('failed', 0)}</h3>
                    <p>Failed</p>
                </div>
                <div class="metric error">
                    <h3>{suite_results.get('errors', 0)}</h3>
                    <p>Errors</p>
                </div>
                <div class="metric">
                    <h3>{suite_results.get('total_tests', 0)}</h3>
                    <p>Total Tests</p>
                </div>
            </div>
            
            <h2>Test Results</h2>
        """
        
        # Add individual test results
        for test_result in suite_results.get('test_results', []):
            status_class = test_result.get('status', 'unknown')
            html_content += f"""
            <div class="test-result {status_class}">
                <h3>{test_result.get('test_name', 'Unnamed Test')}</h3>
                <p><strong>Status:</strong> {test_result.get('status', 'Unknown').upper()}</p>
                <p><strong>Execution Time:</strong> {test_result.get('execution_time', 0):.2f} seconds</p>
                
                {f'<p><strong>Error:</strong> {test_result.get("error_message", "")}</p>' if test_result.get('error_message') else ''}
                
                {f'<img class="screenshot" src="{test_result.get("screenshot_path", "")}" alt="Test Screenshot" />' if test_result.get('screenshot_path') else ''}
                
                <div class="test-steps">
                    <h4>Steps Executed ({len(test_result.get('steps_executed', []))})</h4>
            """
            
            # Add steps
            for step in test_result.get('steps_executed', []):
                step_class = 'success' if step.get('success') else 'failure'
                html_content += f"""
                <div class="step {step_class}">
                    <strong>Step {step.get('step', 'N/A')}:</strong> {step.get('action', 'Unknown')}
                    {f' - {step.get("error", "")}' if step.get('error') else ''}
                </div>
                """
            
            # Add assertions
            if test_result.get('assertions'):
                html_content += f"""
                <h4>Assertions ({len(test_result.get('assertions', []))})</h4>
                """
                for assertion in test_result.get('assertions', []):
                    assertion_class = 'success' if assertion.get('passed') else 'failure'
                    html_content += f"""
                    <div class="step {assertion_class}">
                        <strong>{assertion.get('type', 'Unknown')}:</strong> 
                        Expected: {assertion.get('expected', 'N/A')}, 
                        Actual: {assertion.get('actual', 'N/A')}
                    </div>
                    """
            
            html_content += "</div></div>"
        
        html_content += """
            </body>
            </html>
        """
        
        # Write HTML file
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def close(self) -> None:
        """Close the WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            finally:
                self.driver = None
    
    def __enter__(self):
        """Context manager entry"""
        self.setup_driver()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

# Global executor instance
selenium_executor = SeleniumTestExecutor()
