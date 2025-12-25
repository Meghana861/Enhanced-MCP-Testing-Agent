"""
Main Orchestrator for QA Agent Pro
Coordinates all testing agents and services
"""

import asyncio
import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from services.enhanced_selenium_executor import EnhancedSeleniumExecutor
from services.enhanced_business_executor import EnhancedBusinessExecutor
from services.website_analyzer_agent import WebsiteAnalyzerAgent
from services.test_case_generator_agent import TestCaseGeneratorAgent
from services.test_executor_agent import TestExecutorAgent
from services.report_analyzer_agent import ReportAnalyzerAgent
from services.healing_agent import HealingAgent
from services.brd_analyzer import BRDAnalyzer
from services.enhanced_logger import EnhancedLogger
from services.test_data_generator import TestDataGenerator
from services.test_scheduler import TestScheduler
from services.visual_regression_executor import VisualRegressionExecutor
from models.schemas import TestRequest, TestResult, TestConfiguration

class MainOrchestrator:
    """
    Main orchestrator that coordinates all testing agents and services
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the main orchestrator with configuration"""
        self.config = config or {}
        self.logger = EnhancedLogger()
        self.test_scheduler = TestScheduler()
        
        # Initialize all services
        self._initialize_services()
        
    def _initialize_services(self):
        """Initialize all testing services"""
        self.selenium_executor = EnhancedSeleniumExecutor()
        self.business_executor = EnhancedBusinessExecutor()
        self.website_analyzer = WebsiteAnalyzerAgent()
        self.test_case_generator = TestCaseGeneratorAgent()
        self.test_executor = TestExecutorAgent()
        self.report_analyzer = ReportAnalyzerAgent()
        self.healing_agent = HealingAgent(self.config.get('healing', {}))
        self.brd_analyzer = BRDAnalyzer()
        self.test_data_generator = TestDataGenerator()
        self.visual_regression = VisualRegressionExecutor()
        
    async def run_comprehensive_test(self, test_request: TestRequest) -> TestResult:
        """
        Run a comprehensive test suite
        
        Args:
            test_request: Test request configuration
            
        Returns:
            TestResult: Complete test execution results
        """
        try:
            self.logger.info(f"Starting comprehensive test for: {test_request.target_url}")
            
            # Phase 1: Website Analysis (Discovery Phase)
            analysis_result = await self._analyze_website(test_request)
            
            # Phase 2: Test Generation
            test_suite = await self._generate_test_suite(test_request, analysis_result)
            
            # Phase 3: Test Execution
            execution_results = await self._execute_test_suite(test_suite)
            
            # Phase 4: Analysis Phase - AI-powered analysis and reporting
            analysis_results = await self._analyze_results(execution_results)
            
            # Phase 5: Visual Regression Testing
            visual_results = await self._run_visual_regression(test_request)
            
            # Phase 6: Business Logic Validation
            business_results = await self._validate_business_logic(test_request)
            
            # Compile final results
            final_result = TestResult(
                test_id=test_request.test_id,
                status="completed",
                timestamp=datetime.now(),
                analysis_result=analysis_result,
                execution_results=execution_results,
                analysis_results=analysis_results,
                visual_results=visual_results,
                business_results=business_results
            )
            
            self.logger.info(f"Test completed successfully: {test_request.test_id}")
            return final_result
            
        except Exception as e:
            self.logger.error(f"Test execution failed: {str(e)}")
            return TestResult(
                test_id=test_request.test_id,
                status="failed",
                timestamp=datetime.now(),
                error=str(e)
            )
    
    async def _analyze_website(self, test_request: TestRequest) -> Dict[str, Any]:
        """Analyze website comprehensively using WebsiteAnalyzerAgent"""
        try:
            self.logger.info("Starting website analysis...")
            
            # Use the WebsiteAnalyzerAgent for comprehensive discovery
            discovery_result = await self.website_analyzer.perform_deep_discovery(
                base_url=test_request.target_url,
                discovery_config={
                    'deep_crawl': True,
                    'api_discovery': True,
                    'dynamic_analysis': True,
                    'interactive_discovery': True,
                    'security_scanning': True,
                    'performance_analysis': True
                }
            )
            
            self.logger.info("Website analysis completed successfully")
            return discovery_result
            
        except Exception as e:
            self.logger.error(f"Website analysis failed: {str(e)}")
            return {}
    
    async def _generate_test_suite(self, test_request: TestRequest, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive test suite using TestCaseGeneratorAgent"""
        try:
            self.logger.info("Starting test suite generation...")
            
            # Generate comprehensive test suite using the TestCaseGeneratorAgent
            test_suite = await self.test_case_generator.generate_comprehensive_test_suite(
                website_map=analysis.get('website_map', {}),
                generation_config={
                    'generate_functional_tests': True,
                    'generate_ui_tests': True,
                    'generate_api_tests': True,
                    'generate_security_tests': True,
                    'generate_performance_tests': True,
                    'generate_accessibility_tests': True,
                    'include_negative_tests': True,
                    'include_boundary_tests': True
                }
            )
            
            self.logger.info(f"Generated test suite with {sum(len(tests) for tests in test_suite.get('test_cases', {}).values())} test cases")
            return test_suite
            
        except Exception as e:
            self.logger.error(f"Test suite generation failed: {str(e)}")
            return {}
    
    async def _execute_test_suite(self, test_suite: Dict[str, Any]) -> Dict[str, Any]:
        """Execute test suite using TestExecutorAgent"""
        try:
            self.logger.info("Starting test suite execution...")
            
            # Execute comprehensive test suite using TestExecutorAgent
            execution_results = await self.test_executor.execute_test_suite(
                test_suite=test_suite,
                execution_config={
                    'parallel_execution': False,
                    'max_retries': 2,
                    'timeout_seconds': 300,
                    'capture_screenshots': True,
                    'capture_logs': True,
                    'capture_performance': True,
                    'continue_on_failure': True
                }
            )
            
            self.logger.info("Test suite execution completed")
            return execution_results
            
        except Exception as e:
            self.logger.error(f"Test suite execution failed: {str(e)}")
            return {}
    
    async def _analyze_results(self, execution_results: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze execution results using ReportAnalyzerAgent"""
        try:
            self.logger.info("Starting AI-powered result analysis...")
            
            # Perform comprehensive analysis using ReportAnalyzerAgent
            analysis_results = await self.report_analyzer.analyze_execution_results(
                execution_results=execution_results,
                analysis_config={
                    'perform_root_cause_analysis': True,
                    'generate_business_summary': True,
                    'generate_technical_report': True,
                    'identify_self_healing': True,
                    'perform_trend_analysis': True,
                    'use_ai_analysis': True,
                    'assess_business_impact': True
                }
            )
            
            self.logger.info("Result analysis completed successfully")
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"Result analysis failed: {str(e)}")
            return {}
    
    def _convert_test_case_to_script(self, test_case) -> str:
        """Convert a TestCase object to an executable script"""
        script = f"""
# Test Case: {test_case.title}
# ID: {test_case.id}
# Type: {test_case.test_type.value}
# Priority: {test_case.priority.value}
# Description: {test_case.description}

import asyncio
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class {test_case.id.upper()}TestCase:
    def __init__(self):
        self.test_data = {json.dumps(test_case.test_data, indent=8)}
        self.expected_results = {test_case.expected_results}
        
    async def setup(self):
        \"\"\"Test setup and preconditions\"\"\"
        # Preconditions: {', '.join(test_case.preconditions)}
        pass
        
    async def execute(self):
        \"\"\"Execute test steps\"\"\"
        # Test Steps:
"""
        
        for i, step in enumerate(test_case.test_steps, 1):
            script += f"""        # Step {i}: {step.get('action', '')}
"""
        
        script += f"""        
    async def verify(self):
        \"\"\"Verify test results\"\"\"
        # Expected Results: {', '.join(test_case.expected_results)}
        pass
        
    async def cleanup(self):
        \"\"\"Test cleanup\"\"\"
        # Cleanup: {', '.join(test_case.cleanup_steps)}
        pass

if __name__ == "__main__":
    test = {test_case.id.upper()}TestCase()
    asyncio.run(test.execute())
"""
        return script
    
    async def _run_visual_regression(self, test_request: TestRequest) -> Dict[str, Any]:
        """Run visual regression tests"""
        # Implementation for visual regression
        pass
    
    async def _validate_business_logic(self, test_request: TestRequest) -> Dict[str, Any]:
        """Validate business logic requirements"""
        # Implementation for business logic validation
        pass
    
    async def heal_and_optimize(self, analysis_results: Dict[str, Any], 
                               original_test_suite: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phase 4: Healing Phase - Self-Correction
        Analyzes failed tests and generates healed test cases with improved strategies
        """
        try:
            self.logger.info("Starting Healing Phase - Self-Correction...")
            
            # Use HealingAgent to analyze failures and generate healed test cases
            healing_results = await self.healing_agent.analyze_and_heal(
                analysis_results=analysis_results,
                original_test_suite=original_test_suite
            )
            
            self.logger.info(f"Healing Phase complete: {len(healing_results.get('healed_test_cases', []))} test cases healed")
            
            return healing_results
            
        except Exception as e:
            self.logger.error(f"Healing phase failed: {str(e)}")
            return {
                'error': str(e),
                'healing_session_id': 'failed',
                'healed_test_cases': [],
                'next_execution_plan': {}
            }
    
    async def _analyze_website_deep_discovery(self, target_url: str) -> Dict[str, Any]:
        """Deep website discovery and analysis"""
        try:
            self.logger.info(f"Starting deep discovery for: {target_url}")
            
            # Use WebsiteAnalyzerAgent for comprehensive discovery
            discovery_result = await self.website_analyzer.perform_deep_discovery(
                base_url=target_url,
                discovery_config={
                    'deep_crawl': True,
                    'api_discovery': True,
                    'dynamic_analysis': True,
                    'interactive_discovery': True,
                    'max_depth': 3,
                    'max_pages': 50
                }
            )
            
            return discovery_result
            
        except Exception as e:
            self.logger.error(f"Deep discovery failed: {str(e)}")
            # Return mock discovery for demo purposes
            return {
                'website_url': target_url,
                'discovery_timestamp': datetime.now().isoformat(),
                'pages': [],
                'forms': [],
                'api_endpoints': [],
                'interactive_elements': [],
                'error': str(e)
            }
    
    async def _generate_test_suite(self, website_map: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive test suite from website map"""
        try:
            self.logger.info("Generating comprehensive test suite...")
            
            # Use TestCaseGeneratorAgent
            test_suite = await self.test_case_generator.generate_comprehensive_test_suite(
                website_map=website_map,
                generation_config={
                    'include_functional': True,
                    'include_ui': True,
                    'include_api': True,
                    'include_security': True,
                    'include_performance': True,
                    'use_dynamic_data': True,
                    'prioritize_tests': True
                }
            )
            
            return test_suite
            
        except Exception as e:
            self.logger.error(f"Test suite generation failed: {str(e)}")
            # Return mock test suite for demo purposes
            return {
                'generation_timestamp': datetime.now().isoformat(),
                'test_cases': [],
                'test_data': {},
                'generation_summary': {
                    'total_tests': 0,
                    'error': str(e)
                }
            }
    
    async def _execute_test_suite(self, test_suite: Dict[str, Any]) -> Dict[str, Any]:
        """Execute test suite and perform AI-powered analysis"""
        try:
            self.logger.info("Executing test suite and analyzing results...")
            
            # Execute tests using TestExecutorAgent
            execution_results = await self.test_executor.execute_test_suite(
                test_suite=test_suite,
                execution_config={
                    'parallel_execution': False,
                    'capture_screenshots': True,
                    'capture_logs': True,
                    'capture_performance': True,
                    'capture_network': True
                }
            )
            
            # Analyze results using ReportAnalyzerAgent
            analysis_results = await self.report_analyzer.analyze_execution_results(
                execution_results=execution_results,
                analysis_config={
                    'perform_root_cause_analysis': True,
                    'generate_business_summary': True,
                    'generate_technical_report': True,
                    'identify_self_healing': True,
                    'use_ai_analysis': True,
                    'assess_business_impact': True
                }
            )
            
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"Test execution and analysis failed: {str(e)}")
            # Return mock analysis for demo purposes
            return {
                'execution_summary': {
                    'total_tests': 0,
                    'passed_tests': 0,
                    'failed_tests': 0,
                    'error': str(e)
                },
                'root_cause_analyses': [],
                'business_summary': {},
                'technical_report': {}
            }
    
    async def complete_autonomous_cycle(self, target_website: str) -> Dict[str, Any]:
        """
        Complete autonomous testing cycle with all 4 phases:
        Discovery → Generation → Analysis → Healing
        """
        try:
            self.logger.info(f"Starting complete autonomous testing cycle for: {target_website}")
            
            # Phase 1: Discovery
            self.logger.info("Phase 1: Website Discovery...")
            website_map = await self.discover_website(target_website)
            
            # Phase 2: Generation  
            self.logger.info("Phase 2: Test Case Generation...")
            test_suite = await self.generate_test_suite(website_map)
            
            # Phase 3: Analysis
            self.logger.info("Phase 3: Execution and Analysis...")
            analysis_results = await self.execute_and_analyze(test_suite)
            
            # Phase 4: Healing
            self.logger.info("Phase 4: Self-Healing and Optimization...")
            healing_results = await self.heal_and_optimize(analysis_results, test_suite)
            
            # Compile complete cycle results
            cycle_results = {
                'cycle_id': f"autonomous_cycle_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'target_website': target_website,
                'cycle_completed': datetime.now().isoformat(),
                'phases': {
                    'discovery': website_map,
                    'generation': test_suite,
                    'analysis': analysis_results,
                    'healing': healing_results
                },
                'cycle_summary': {
                    'total_phases': 4,
                    'pages_discovered': len(website_map.get('pages', [])),
                    'tests_generated': len(test_suite.get('test_cases', [])),
                    'tests_executed': len(analysis_results.get('execution_summary', {}).get('test_results', [])),
                    'tests_healed': len(healing_results.get('healed_test_cases', [])),
                    'next_cycle_ready': True
                },
                'next_execution_plan': healing_results.get('next_execution_plan', {})
            }
            
            self.logger.info("Complete autonomous testing cycle finished successfully!")
            return cycle_results
            
        except Exception as e:
            self.logger.error(f"Autonomous testing cycle failed: {str(e)}")
            return {
                'error': str(e),
                'cycle_completed': False,
                'cycle_id': 'failed'
            }

class QAAgentPro:
    """
    Simplified interface for QA Agent Pro with 4-phase autonomous testing:
    Discovery → Generation → Analysis → Healing
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize QA Agent Pro with optional configuration"""
        self.orchestrator = MainOrchestrator(config)
    
    async def discover_website(self, target_url: str) -> Dict[str, Any]:
        """Phase 1: Website Discovery and Mapping"""
        return await self.orchestrator._analyze_website_deep_discovery(target_url)
    
    async def generate_test_suite(self, website_map: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 2: AI-Powered Test Case Generation"""
        return await self.orchestrator._generate_test_suite(website_map)
    
    async def execute_and_analyze(self, test_suite: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 3: Test Execution and AI-Powered Analysis"""
        return await self.orchestrator._execute_test_suite(test_suite)
    
    async def heal_and_optimize(self, analysis_results: Dict[str, Any], 
                               test_suite: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 4: Self-Healing and Test Optimization"""
        return await self.orchestrator.heal_and_optimize(analysis_results, test_suite)
    
    async def complete_autonomous_testing(self, target_website: str) -> Dict[str, Any]:
        """Run complete 4-phase autonomous testing cycle"""
        return await self.orchestrator.complete_autonomous_cycle(target_website)

if __name__ == "__main__":
    # Example usage
    orchestrator = MainOrchestrator()
    # Add example test execution here
