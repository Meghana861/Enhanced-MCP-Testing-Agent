"""
Enhanced Logger
Advanced logging system for QA testing operations
"""

import logging
import json
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path
import traceback
from enum import Enum

class LogLevel(Enum):
    """Log levels for the enhanced logger"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class EnhancedLogger:
    """
    Enhanced logging system with structured logging and multiple output formats
    """
    
    def __init__(self, log_directory: str = "logs", enable_console: bool = True, enable_file: bool = True):
        """
        Initialize the enhanced logger
        
        Args:
            log_directory: Directory to store log files
            enable_console: Whether to log to console
            enable_file: Whether to log to files
        """
        self.log_directory = Path(log_directory)
        self.enable_console = enable_console
        self.enable_file = enable_file
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create log directory if it doesn't exist
        if self.enable_file:
            self.log_directory.mkdir(exist_ok=True)
        
        # Setup loggers
        self._setup_loggers()
        
        # Test execution context
        self.current_test_context = {}
        
    def _setup_loggers(self):
        """Setup logging configuration"""
        # Main logger
        self.logger = logging.getLogger('qa_agent_pro')
        self.logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        if self.enable_console:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            console_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)
        
        # File handler
        if self.enable_file:
            log_file = self.log_directory / f"qa_agent_{self.session_id}.log"
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)
    
    def set_test_context(self, test_id: str, test_name: str, test_type: str = "unknown"):
        """
        Set the current test context for logging
        
        Args:
            test_id: Unique test identifier
            test_name: Human-readable test name
            test_type: Type of test being executed
        """
        self.current_test_context = {
            'test_id': test_id,
            'test_name': test_name,
            'test_type': test_type,
            'start_time': datetime.now().isoformat()
        }
        
        self.info(f"Starting test: {test_name} (ID: {test_id})")
    
    def clear_test_context(self):
        """Clear the current test context"""
        if self.current_test_context:
            test_id = self.current_test_context.get('test_id', 'unknown')
            self.info(f"Completed test: {test_id}")
        
        self.current_test_context = {}
    
    def debug(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log debug message"""
        self._log(LogLevel.DEBUG, message, extra_data)
    
    def info(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log info message"""
        self._log(LogLevel.INFO, message, extra_data)
    
    def warning(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log warning message"""
        self._log(LogLevel.WARNING, message, extra_data)
    
    def error(self, message: str, extra_data: Optional[Dict[str, Any]] = None, exception: Optional[Exception] = None):
        """Log error message"""
        if exception:
            extra_data = extra_data or {}
            extra_data['exception'] = str(exception)
            extra_data['traceback'] = traceback.format_exc()
        
        self._log(LogLevel.ERROR, message, extra_data)
    
    def critical(self, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Log critical message"""
        self._log(LogLevel.CRITICAL, message, extra_data)
    
    def _log(self, level: LogLevel, message: str, extra_data: Optional[Dict[str, Any]] = None):
        """Internal logging method"""
        # Prepare structured log entry
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level.value,
            'message': message,
            'session_id': self.session_id
        }
        
        # Add test context if available
        if self.current_test_context:
            log_entry['test_context'] = self.current_test_context.copy()
        
        # Add extra data if provided
        if extra_data:
            log_entry['extra_data'] = extra_data
        
        # Log to standard logger
        log_method = getattr(self.logger, level.value.lower())
        log_method(message)
        
        # Write structured log to JSON file
        if self.enable_file:
            self._write_structured_log(log_entry)
    
    def _write_structured_log(self, log_entry: Dict[str, Any]):
        """Write structured log entry to JSON file"""
        try:
            json_log_file = self.log_directory / f"structured_logs_{self.session_id}.jsonl"
            with open(json_log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry) + '\\n')
        except Exception as e:
            # Fallback to regular logger if structured logging fails
            self.logger.error(f"Failed to write structured log: {str(e)}")
    
    def log_test_step(self, step_number: int, step_description: str, status: str, 
                     execution_time: float = 0, screenshot_path: Optional[str] = None,
                     additional_data: Optional[Dict[str, Any]] = None):
        """
        Log a test step with detailed information
        
        Args:
            step_number: Step number in the test sequence
            step_description: Description of the test step
            status: Status of the step (passed, failed, skipped)
            execution_time: Time taken to execute the step
            screenshot_path: Path to screenshot if taken
            additional_data: Additional data related to the step
        """
        step_data = {
            'step_number': step_number,
            'description': step_description,
            'status': status,
            'execution_time': execution_time
        }
        
        if screenshot_path:
            step_data['screenshot'] = screenshot_path
        
        if additional_data:
            step_data.update(additional_data)
        
        if status.lower() == 'failed':
            self.error(f"Test step {step_number} failed: {step_description}", step_data)
        elif status.lower() == 'passed':
            self.info(f"Test step {step_number} passed: {step_description}", step_data)
        else:
            self.warning(f"Test step {step_number} {status}: {step_description}", step_data)
    
    def log_test_result(self, test_result: Dict[str, Any]):
        """
        Log complete test result
        
        Args:
            test_result: Complete test result dictionary
        """
        test_id = test_result.get('test_id', 'unknown')
        status = test_result.get('status', 'unknown')
        
        if status.lower() == 'passed':
            self.info(f"Test {test_id} completed successfully", test_result)
        elif status.lower() == 'failed':
            self.error(f"Test {test_id} failed", test_result)
        else:
            self.warning(f"Test {test_id} completed with status: {status}", test_result)
    
    def log_performance_metrics(self, metrics: Dict[str, Any]):
        """
        Log performance metrics
        
        Args:
            metrics: Performance metrics dictionary
        """
        self.info("Performance metrics recorded", {'performance_metrics': metrics})
    
    def log_business_validation(self, validation_result: Dict[str, Any]):
        """
        Log business validation results
        
        Args:
            validation_result: Business validation result
        """
        validation_type = validation_result.get('test_type', 'unknown')
        success = validation_result.get('success', False)
        
        if success:
            self.info(f"Business validation passed: {validation_type}", validation_result)
        else:
            self.error(f"Business validation failed: {validation_type}", validation_result)
    
    def log_security_finding(self, finding: Dict[str, Any]):
        """
        Log security finding
        
        Args:
            finding: Security finding details
        """
        severity = finding.get('severity', 'unknown')
        finding_type = finding.get('type', 'security_issue')
        
        if severity.lower() in ['high', 'critical']:
            self.critical(f"Security finding: {finding_type}", finding)
        elif severity.lower() == 'medium':
            self.error(f"Security finding: {finding_type}", finding)
        else:
            self.warning(f"Security finding: {finding_type}", finding)
    
    def log_api_request(self, method: str, url: str, status_code: int, 
                       response_time: float, request_data: Optional[Dict] = None,
                       response_data: Optional[Dict] = None):
        """
        Log API request and response details
        
        Args:
            method: HTTP method
            url: Request URL
            status_code: Response status code
            response_time: Response time in seconds
            request_data: Request payload
            response_data: Response data
        """
        api_log_data = {
            'method': method,
            'url': url,
            'status_code': status_code,
            'response_time': response_time
        }
        
        if request_data:
            api_log_data['request_data'] = request_data
        
        if response_data:
            api_log_data['response_data'] = response_data
        
        if 200 <= status_code < 300:
            self.info(f"API request successful: {method} {url}", api_log_data)
        elif 400 <= status_code < 500:
            self.warning(f"API client error: {method} {url} - {status_code}", api_log_data)
        elif status_code >= 500:
            self.error(f"API server error: {method} {url} - {status_code}", api_log_data)
        else:
            self.info(f"API request: {method} {url} - {status_code}", api_log_data)
    
    def generate_test_report(self, test_session_data: Dict[str, Any]) -> str:
        """
        Generate a comprehensive test report
        
        Args:
            test_session_data: Complete test session data
            
        Returns:
            Path to generated report file
        """
        try:
            report_file = self.log_directory / f"test_report_{self.session_id}.json"
            
            report_data = {
                'session_id': self.session_id,
                'report_generated': datetime.now().isoformat(),
                'test_session_data': test_session_data,
                'summary': self._generate_report_summary(test_session_data)
            }
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2)
            
            self.info(f"Test report generated: {report_file}")
            return str(report_file)
            
        except Exception as e:
            self.error(f"Failed to generate test report: {str(e)}", exception=e)
            return ""
    
    def _generate_report_summary(self, test_session_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics for the test report"""
        summary = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'skipped_tests': 0,
            'total_execution_time': 0,
            'success_rate': 0.0
        }
        
        # Calculate summary from test session data
        tests = test_session_data.get('tests', [])
        summary['total_tests'] = len(tests)
        
        for test in tests:
            status = test.get('status', 'unknown').lower()
            if status == 'passed':
                summary['passed_tests'] += 1
            elif status == 'failed':
                summary['failed_tests'] += 1
            elif status == 'skipped':
                summary['skipped_tests'] += 1
            
            summary['total_execution_time'] += test.get('execution_time', 0)
        
        if summary['total_tests'] > 0:
            summary['success_rate'] = (summary['passed_tests'] / summary['total_tests']) * 100
        
        return summary
    
    def cleanup(self):
        """Cleanup logging resources"""
        # Close all handlers
        for handler in self.logger.handlers:
            handler.close()
        
        self.info("Logger cleanup completed")
