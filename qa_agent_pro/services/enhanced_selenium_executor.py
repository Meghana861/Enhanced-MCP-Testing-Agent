"""
Enhanced Selenium Executor
Advanced Selenium-based test execution with intelligent element detection and robust error handling
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
import time
import json
from datetime import datetime

class EnhancedSeleniumExecutor:
    """
    Enhanced Selenium executor with advanced features for autonomous testing
    """
    
    def __init__(self, browser: str = "chrome", headless: bool = False):
        """
        Initialize the enhanced selenium executor
        
        Args:
            browser: Browser to use (chrome, firefox)
            headless: Whether to run in headless mode
        """
        self.browser = browser
        self.headless = headless
        self.driver = None
        self.wait = None
        self.actions = None
        self.execution_log = []
        
    def initialize_driver(self) -> webdriver:
        """Initialize and configure the WebDriver"""
        try:
            if self.browser.lower() == "chrome":
                options = webdriver.ChromeOptions()
                if self.headless:
                    options.add_argument("--headless")
                options.add_argument("--no-sandbox")
                options.add_argument("--disable-dev-shm-usage")
                options.add_argument("--disable-gpu")
                options.add_argument("--window-size=1920,1080")
                
                self.driver = webdriver.Chrome(
                    service=webdriver.chrome.service.Service(ChromeDriverManager().install()),
                    options=options
                )
            elif self.browser.lower() == "firefox":
                options = webdriver.FirefoxOptions()
                if self.headless:
                    options.add_argument("--headless")
                
                self.driver = webdriver.Firefox(
                    service=webdriver.firefox.service.Service(GeckoDriverManager().install()),
                    options=options
                )
            
            self.wait = WebDriverWait(self.driver, 10)
            self.actions = ActionChains(self.driver)
            self.driver.maximize_window()
            
            logging.info(f"Successfully initialized {self.browser} driver")
            return self.driver
            
        except Exception as e:
            logging.error(f"Failed to initialize driver: {str(e)}")
            raise
    
    def intelligent_element_finder(self, element_descriptor: Dict[str, Any]) -> Optional[object]:
        """
        Intelligently find elements using multiple strategies
        
        Args:
            element_descriptor: Dictionary containing element identification strategies
            
        Returns:
            WebElement if found, None otherwise
        """
        strategies = [
            (By.ID, element_descriptor.get('id')),
            (By.NAME, element_descriptor.get('name')),
            (By.CLASS_NAME, element_descriptor.get('class')),
            (By.CSS_SELECTOR, element_descriptor.get('css_selector')),
            (By.XPATH, element_descriptor.get('xpath')),
            (By.TAG_NAME, element_descriptor.get('tag')),
            (By.LINK_TEXT, element_descriptor.get('link_text')),
            (By.PARTIAL_LINK_TEXT, element_descriptor.get('partial_link_text'))
        ]
        
        for strategy, value in strategies:
            if value:
                try:
                    element = self.wait.until(EC.presence_of_element_located((strategy, value)))
                    logging.info(f"Element found using {strategy.name}: {value}")
                    return element
                except TimeoutException:
                    continue
        
        # Fallback: Try to find by text content
        if element_descriptor.get('text'):
            try:
                xpath = f"//*[contains(text(), '{element_descriptor['text']}')]"
                element = self.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
                logging.info(f"Element found by text content: {element_descriptor['text']}")
                return element
            except TimeoutException:
                pass
        
        logging.warning(f"Element not found: {element_descriptor}")
        return None
    
    def execute_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single test action
        
        Args:
            action: Action configuration dictionary
            
        Returns:
            Execution result
        """
        action_type = action.get('type')
        result = {
            'action': action,
            'timestamp': datetime.now().isoformat(),
            'success': False,
            'message': '',
            'screenshot': None
        }
        
        try:
            if action_type == 'navigate':
                self.driver.get(action['url'])
                result['success'] = True
                result['message'] = f"Navigated to {action['url']}"
                
            elif action_type == 'click':
                element = self.intelligent_element_finder(action['element'])
                if element:
                    self.wait.until(EC.element_to_be_clickable(element))
                    element.click()
                    result['success'] = True
                    result['message'] = "Element clicked successfully"
                else:
                    result['message'] = "Element not found for clicking"
                    
            elif action_type == 'input':
                element = self.intelligent_element_finder(action['element'])
                if element:
                    element.clear()
                    element.send_keys(action['value'])
                    result['success'] = True
                    result['message'] = f"Input '{action['value']}' entered successfully"
                else:
                    result['message'] = "Element not found for input"
                    
            elif action_type == 'verify_text':
                element = self.intelligent_element_finder(action['element'])
                if element:
                    actual_text = element.text
                    expected_text = action['expected_text']
                    if expected_text in actual_text:
                        result['success'] = True
                        result['message'] = "Text verification passed"
                    else:
                        result['message'] = f"Text verification failed. Expected: '{expected_text}', Actual: '{actual_text}'"
                else:
                    result['message'] = "Element not found for text verification"
                    
            elif action_type == 'wait':
                time.sleep(action.get('duration', 1))
                result['success'] = True
                result['message'] = f"Waited for {action.get('duration', 1)} seconds"
                
            elif action_type == 'screenshot':
                screenshot_path = f"screenshots/{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                self.driver.save_screenshot(screenshot_path)
                result['success'] = True
                result['message'] = f"Screenshot saved to {screenshot_path}"
                result['screenshot'] = screenshot_path
                
        except Exception as e:
            result['message'] = f"Action failed: {str(e)}"
            logging.error(f"Action execution failed: {str(e)}")
        
        self.execution_log.append(result)
        return result
    
    def execute_test_sequence(self, test_sequence: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Execute a sequence of test actions
        
        Args:
            test_sequence: List of actions to execute
            
        Returns:
            Complete execution results
        """
        if not self.driver:
            self.initialize_driver()
        
        results = {
            'test_id': f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'start_time': datetime.now().isoformat(),
            'actions': [],
            'success': True,
            'total_actions': len(test_sequence),
            'successful_actions': 0,
            'failed_actions': 0
        }
        
        for action in test_sequence:
            action_result = self.execute_action(action)
            results['actions'].append(action_result)
            
            if action_result['success']:
                results['successful_actions'] += 1
            else:
                results['failed_actions'] += 1
                if action.get('critical', False):
                    results['success'] = False
                    logging.error(f"Critical action failed: {action}")
                    break
        
        results['end_time'] = datetime.now().isoformat()
        results['execution_log'] = self.execution_log
        
        logging.info(f"Test sequence completed. Success: {results['success']}")
        return results
    
    def cleanup(self):
        """Clean up resources and close driver"""
        if self.driver:
            self.driver.quit()
            logging.info("Driver closed successfully")
    
    def __enter__(self):
        """Context manager entry"""
        self.initialize_driver()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.cleanup()
