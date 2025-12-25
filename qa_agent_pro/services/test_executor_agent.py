"""
Test Executor Agent
Comprehensive test execution engine that captures all execution data
Coordinates with various executors and collects detailed results
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import json
import base64
import traceback
from pathlib import Path
import time
from dataclasses import dataclass, asdict
from enum import Enum

# Import existing executors
from .enhanced_selenium_executor import EnhancedSeleniumExecutor
from .enhanced_business_executor import EnhancedBusinessExecutor
from .visual_regression_executor import VisualRegressionExecutor
from .test_scheduler import TestScheduler

class TestStatus(Enum):
    """Test execution status"""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"
    BLOCKED = "blocked"

class FailureType(Enum):
    """Types of test failures"""
    ASSERTION_FAILURE = "assertion_failure"
    ELEMENT_NOT_FOUND = "element_not_found"
    TIMEOUT = "timeout"
    NETWORK_ERROR = "network_error"
    SCRIPT_ERROR = "script_error"
    PERFORMANCE_ISSUE = "performance_issue"
    VISUAL_DIFFERENCE = "visual_difference"
    SECURITY_VIOLATION = "security_violation"
    BUSINESS_LOGIC_FAILURE = "business_logic_failure"
    ENVIRONMENT_ISSUE = "environment_issue"

@dataclass
class TestExecutionResult:
    """Comprehensive test execution result"""
    test_id: str
    test_title: str
    test_type: str
    status: TestStatus
    start_time: datetime
    end_time: datetime
    duration: float
    
    # Core results
    passed: bool
    failed: bool
    error_message: Optional[str]
    failure_type: Optional[FailureType]
    stack_trace: Optional[str]
    
    # Evidence and artifacts
    screenshots: List[Dict[str, str]]  # {"name": "screenshot_name", "path": "file_path", "base64": "data"}
    logs: List[Dict[str, Any]]  # Log entries with timestamps
    performance_metrics: Dict[str, Any]
    network_requests: List[Dict[str, Any]]
    console_errors: List[str]
    
    # Test-specific data
    test_data_used: Dict[str, Any]
    assertions_made: List[Dict[str, Any]]
    steps_executed: List[Dict[str, Any]]
    
    # Environment info
    browser_info: Dict[str, str]
    environment: Dict[str, str]
    
    # Business context
    business_impact: str
    affected_features: List[str]
    
    # Metadata
    retry_count: int
    tags: List[str]
    dependencies: List[str]

class TestExecutorAgent:
    """
    Comprehensive test executor that orchestrates all test execution
    and collects detailed results for analysis
    """
    
    def __init__(self, results_dir: str = "test_results"):
        """Initialize the Test Executor Agent"""
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(exist_ok=True)
        
        # Initialize executors
        self.selenium_executor = EnhancedSeleniumExecutor()
        self.business_executor = EnhancedBusinessExecutor()
        self.visual_executor = VisualRegressionExecutor()
        self.scheduler = TestScheduler()
        
        # Execution state
        self.execution_session = {
            'session_id': self._generate_session_id(),
            'start_time': None,
            'end_time': None,
            'total_tests': 0,
            'results': [],
            'summary': {},
            'environment_info': self._get_environment_info()
        }
        
        # Performance monitoring
        self.performance_tracker = {
            'cpu_usage': [],
            'memory_usage': [],
            'network_stats': [],
            'system_metrics': []
        }
        
    async def execute_test_suite(self, test_suite: Dict[str, Any], 
                                execution_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute comprehensive test suite and collect all results
        
        Args:
            test_suite: Complete test suite from TestCaseGeneratorAgent
            execution_config: Execution configuration parameters
            
        Returns:
            Complete execution results with all artifacts
        """
        config = execution_config or self._get_default_execution_config()
        
        execution_summary = {
            'session_id': self.execution_session['session_id'],
            'execution_started': datetime.now().isoformat(),
            'execution_config': config,
            'test_results': [],
            'execution_summary': {},
            'artifacts': {
                'screenshots': [],
                'logs': [],
                'performance_data': {},
                'network_traces': [],
                'error_traces': []
            },
            'analysis_data': {
                'failure_patterns': [],
                'performance_trends': {},
                'error_distribution': {},
                'business_impact_analysis': {}
            }
        }
        
        try:
            logging.info(f"Starting test suite execution - Session: {self.execution_session['session_id']}")
            self.execution_session['start_time'] = datetime.now()
            
            # Phase 1: Pre-execution setup
            await self._setup_execution_environment(config)
            
            # Phase 2: Execute tests by type
            all_test_cases = self._flatten_test_suite(test_suite)
            self.execution_session['total_tests'] = len(all_test_cases)
            
            # Execute tests in priority order
            for test_case in all_test_cases:
                result = await self._execute_single_test(test_case, config)
                execution_summary['test_results'].append(result)
                self.execution_session['results'].append(result)
                
                # Real-time analysis for early failure detection
                if result.status == TestStatus.FAILED:
                    await self._perform_immediate_analysis(result)
                
                # Brief pause between tests
                await asyncio.sleep(config.get('test_interval', 1))
            
            # Phase 3: Post-execution cleanup and analysis
            self.execution_session['end_time'] = datetime.now()
            
            # Generate execution summary
            execution_summary['execution_summary'] = self._generate_execution_summary()
            execution_summary['execution_completed'] = datetime.now().isoformat()
            
            # Collect all artifacts
            execution_summary['artifacts'] = await self._collect_all_artifacts()
            
            # Prepare analysis data for ReportAnalyzerAgent
            execution_summary['analysis_data'] = await self._prepare_analysis_data()
            
            logging.info(f"Test suite execution completed - {len(execution_summary['test_results'])} tests executed")
            
        except Exception as e:
            logging.error(f"Test suite execution failed: {str(e)}")
            execution_summary['execution_error'] = str(e)
            execution_summary['execution_stack_trace'] = traceback.format_exc()
        
        return execution_summary
    
    async def _execute_single_test(self, test_case, config: Dict[str, Any]) -> TestExecutionResult:
        """Execute a single test case with comprehensive monitoring"""
        test_id = getattr(test_case, 'id', 'unknown')
        start_time = datetime.now()
        
        result = TestExecutionResult(
            test_id=test_id,
            test_title=getattr(test_case, 'title', 'Unknown Test'),
            test_type=getattr(test_case, 'test_type', 'unknown').value if hasattr(getattr(test_case, 'test_type', None), 'value') else 'unknown',
            status=TestStatus.PENDING,
            start_time=start_time,
            end_time=start_time,
            duration=0.0,
            passed=False,
            failed=False,
            error_message=None,
            failure_type=None,
            stack_trace=None,
            screenshots=[],
            logs=[],
            performance_metrics={},
            network_requests=[],
            console_errors=[],
            test_data_used=getattr(test_case, 'test_data', {}),
            assertions_made=[],
            steps_executed=[],
            browser_info={},
            environment=self.execution_session['environment_info'],
            business_impact="",
            affected_features=[],
            retry_count=0,
            tags=getattr(test_case, 'tags', []),
            dependencies=getattr(test_case, 'dependencies', [])
        )
        
        try:
            result.status = TestStatus.RUNNING
            logging.info(f"Executing test: {result.test_title} (ID: {test_id})")
            
            # Route to appropriate executor based on test type
            execution_result = await self._route_test_execution(test_case, config)
            
            # Process execution result
            result = self._process_execution_result(result, execution_result)
            
            # Capture artifacts
            await self._capture_test_artifacts(result, execution_result)
            
            # Determine final status
            result.status = TestStatus.PASSED if result.passed else TestStatus.FAILED
            
        except Exception as e:
            result.status = TestStatus.ERROR
            result.failed = True
            result.error_message = str(e)
            result.stack_trace = traceback.format_exc()
            result.failure_type = self._classify_failure_type(e)
            
            # Capture error artifacts
            await self._capture_error_artifacts(result, e)
            
            logging.error(f"Test execution failed: {test_id} - {str(e)}")
        
        finally:
            result.end_time = datetime.now()
            result.duration = (result.end_time - result.start_time).total_seconds()
        
        return result
    
    async def _route_test_execution(self, test_case, config: Dict[str, Any]) -> Dict[str, Any]:
        """Route test to appropriate executor based on test type"""
        test_type = getattr(test_case, 'test_type', None)
        
        if not test_type:
            raise ValueError("Test case missing test_type")
        
        test_type_value = test_type.value if hasattr(test_type, 'value') else str(test_type)
        
        if test_type_value in ['functional', 'ui', 'integration']:
            return await self._execute_selenium_test(test_case, config)
        elif test_type_value == 'api':
            return await self._execute_api_test(test_case, config)
        elif test_type_value == 'performance':
            return await self._execute_performance_test(test_case, config)
        elif test_type_value == 'security':
            return await self._execute_security_test(test_case, config)
        elif test_type_value == 'accessibility':
            return await self._execute_accessibility_test(test_case, config)
        else:
            return await self._execute_generic_test(test_case, config)
    
    async def _execute_selenium_test(self, test_case, config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute UI/Functional test using Selenium"""
        try:
            # Convert test case to selenium actions
            actions = self._convert_test_case_to_selenium_actions(test_case)
            
            # Execute using enhanced selenium executor
            result = self.selenium_executor.execute_test_sequence(actions)
            
            # Capture additional UI-specific data
            ui_data = await self._capture_ui_specific_data()
            result.update(ui_data)
            
            return result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': 'selenium_execution_error',
                'artifacts': {}
            }
    
    async def _execute_api_test(self, test_case, config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute API test"""
        try:
            # Extract API endpoint and data from test case
            test_data = getattr(test_case, 'test_data', {})
            steps = getattr(test_case, 'test_steps', [])
            
            # Execute API calls
            api_results = []
            for step in steps:
                if 'api' in step.get('action', '').lower():
                    api_result = await self._execute_api_call(step, test_data)
                    api_results.append(api_result)
            
            return {
                'success': len([r for r in api_results if r.get('success', False)]) == len(api_results),
                'api_results': api_results,
                'performance_metrics': self._calculate_api_performance(api_results),
                'artifacts': {'api_logs': api_results}
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': 'api_execution_error',
                'artifacts': {}
            }
    
    async def _execute_performance_test(self, test_case, config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute performance test"""
        try:
            # Start performance monitoring
            performance_start = time.time()
            
            # Execute the test while monitoring performance
            base_result = await self._execute_selenium_test(test_case, config)
            
            performance_end = time.time()
            duration = performance_end - performance_start
            
            # Collect performance metrics
            performance_metrics = {
                'execution_time': duration,
                'memory_usage': self._get_memory_usage(),
                'cpu_usage': self._get_cpu_usage(),
                'network_metrics': self._get_network_metrics(),
                'page_load_times': self._get_page_load_times(),
                'resource_usage': self._get_resource_usage()
            }
            
            # Determine if performance thresholds were met
            performance_passed = self._evaluate_performance_thresholds(performance_metrics, test_case)
            
            base_result.update({
                'performance_metrics': performance_metrics,
                'performance_passed': performance_passed,
                'artifacts': {'performance_data': performance_metrics}
            })
            
            return base_result
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': 'performance_execution_error',
                'artifacts': {}
            }
    
    async def _execute_security_test(self, test_case, config: Dict[str, Any]) -> Dict[str, Any]:
        """Execute security test"""
        try:
            security_results = []
            test_data = getattr(test_case, 'test_data', {})
            
            # Execute security-specific checks
            if 'sql_injection' in test_data:
                sql_result = await self._test_sql_injection(test_case)
                security_results.append(sql_result)
            
            if 'xss_payloads' in test_data:
                xss_result = await self._test_xss_protection(test_case)
                security_results.append(xss_result)
            
            # Check security headers
            headers_result = await self._test_security_headers(test_case)
            security_results.append(headers_result)
            
            # Evaluate overall security
            security_passed = all(result.get('passed', False) for result in security_results)
            
            return {
                'success': security_passed,
                'security_results': security_results,
                'security_score': self._calculate_security_score(security_results),
                'artifacts': {'security_logs': security_results}
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'error_type': 'security_execution_error',
                'artifacts': {}
            }
    
    async def _capture_test_artifacts(self, result: TestExecutionResult, execution_result: Dict[str, Any]):
        """Capture all test artifacts (screenshots, logs, etc.)"""
        try:
            # Capture screenshots
            if self.selenium_executor.driver:
                screenshot_path = await self._take_screenshot(result.test_id)
                if screenshot_path:
                    result.screenshots.append({
                        'name': f"{result.test_id}_final",
                        'path': str(screenshot_path),
                        'base64': self._encode_screenshot_base64(screenshot_path),
                        'timestamp': datetime.now().isoformat()
                    })
            
            # Capture logs
            logs = execution_result.get('logs', [])
            for log_entry in logs:
                result.logs.append({
                    'timestamp': datetime.now().isoformat(),
                    'level': log_entry.get('level', 'INFO'),
                    'message': log_entry.get('message', ''),
                    'source': log_entry.get('source', 'test_executor')
                })
            
            # Capture performance metrics
            result.performance_metrics = execution_result.get('performance_metrics', {})
            
            # Capture network requests
            result.network_requests = execution_result.get('network_requests', [])
            
            # Capture console errors
            result.console_errors = execution_result.get('console_errors', [])
            
            # Capture browser info
            if self.selenium_executor.driver:
                result.browser_info = {
                    'browser_name': self.selenium_executor.driver.capabilities.get('browserName', 'unknown'),
                    'browser_version': self.selenium_executor.driver.capabilities.get('browserVersion', 'unknown'),
                    'platform': self.selenium_executor.driver.capabilities.get('platformName', 'unknown')
                }
            
        except Exception as e:
            logging.warning(f"Failed to capture some artifacts: {str(e)}")
    
    def _classify_failure_type(self, exception: Exception) -> FailureType:
        """Classify the type of failure based on exception"""
        error_message = str(exception).lower()
        
        if 'timeout' in error_message:
            return FailureType.TIMEOUT
        elif 'element not found' in error_message or 'no such element' in error_message:
            return FailureType.ELEMENT_NOT_FOUND
        elif 'assertion' in error_message or 'expected' in error_message:
            return FailureType.ASSERTION_FAILURE
        elif 'network' in error_message or 'connection' in error_message:
            return FailureType.NETWORK_ERROR
        elif 'script' in error_message or 'javascript' in error_message:
            return FailureType.SCRIPT_ERROR
        elif 'performance' in error_message or 'slow' in error_message:
            return FailureType.PERFORMANCE_ISSUE
        elif 'security' in error_message or 'unauthorized' in error_message:
            return FailureType.SECURITY_VIOLATION
        elif 'business' in error_message or 'logic' in error_message:
            return FailureType.BUSINESS_LOGIC_FAILURE
        else:
            return FailureType.ENVIRONMENT_ISSUE
    
    async def _prepare_analysis_data(self) -> Dict[str, Any]:
        """Prepare comprehensive analysis data for ReportAnalyzerAgent"""
        analysis_data = {
            'execution_metadata': {
                'session_id': self.execution_session['session_id'],
                'total_tests': self.execution_session['total_tests'],
                'execution_duration': self._calculate_total_execution_time(),
                'environment': self.execution_session['environment_info']
            },
            'failure_analysis': {
                'failed_tests': [r for r in self.execution_session['results'] if r.status == TestStatus.FAILED],
                'failure_patterns': self._analyze_failure_patterns(),
                'error_distribution': self._analyze_error_distribution(),
                'common_failure_points': self._identify_common_failure_points()
            },
            'performance_analysis': {
                'performance_trends': self._analyze_performance_trends(),
                'slow_operations': self._identify_slow_operations(),
                'resource_utilization': self._analyze_resource_utilization()
            },
            'business_impact_analysis': {
                'critical_failures': self._identify_critical_failures(),
                'affected_user_journeys': self._analyze_affected_user_journeys(),
                'business_risk_assessment': self._assess_business_risk()
            },
            'artifacts_summary': {
                'total_screenshots': sum(len(r.screenshots) for r in self.execution_session['results']),
                'total_log_entries': sum(len(r.logs) for r in self.execution_session['results']),
                'error_traces_count': len([r for r in self.execution_session['results'] if r.stack_trace])
            },
            'self_healing_opportunities': {
                'element_locator_issues': self._identify_locator_issues(),
                'timing_issues': self._identify_timing_issues(),
                'data_dependency_issues': self._identify_data_issues(),
                'environment_issues': self._identify_environment_issues()
            }
        }
        
        return analysis_data
    
    # Helper methods for various test execution types and analysis
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        from datetime import datetime
        import hashlib
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:12]
    
    def _get_environment_info(self) -> Dict[str, str]:
        """Get environment information"""
        import platform
        import os
        
        return {
            'platform': platform.platform(),
            'python_version': platform.python_version(),
            'os': platform.system(),
            'hostname': platform.node(),
            'user': os.getenv('USER', 'unknown'),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_default_execution_config(self) -> Dict[str, Any]:
        """Get default execution configuration"""
        return {
            'parallel_execution': False,
            'max_retries': 2,
            'timeout_seconds': 300,
            'capture_screenshots': True,
            'capture_logs': True,
            'capture_performance': True,
            'test_interval': 1,
            'continue_on_failure': True,
            'browser_options': {
                'headless': True,
                'window_size': '1920,1080'
            }
        }
    
    # Additional helper methods would be implemented for:
    # - Screenshot capture and encoding
    # - Performance metric collection
    # - Network request monitoring
    # - Log aggregation
    # - Failure pattern analysis
    # - Business impact assessment
    # - Self-healing opportunity identification
    # And more specialized execution and analysis methods...
