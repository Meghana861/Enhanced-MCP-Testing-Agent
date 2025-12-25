"""
Services package for QA Agent Pro
Contains all the core testing services and agents
"""

__version__ = "1.0.0"
__author__ = "QA Agent Pro Team"

# Import only the services that exist
try:
    from .enhanced_selenium_executor import EnhancedSeleniumExecutor
except ImportError:
    EnhancedSeleniumExecutor = None

try:
    from .enhanced_business_executor import EnhancedBusinessExecutor
except ImportError:
    EnhancedBusinessExecutor = None

try:
    from .enhanced_logger import EnhancedLogger
except ImportError:
    EnhancedLogger = None

try:
    from .test_data_generator import TestDataGenerator
except ImportError:
    TestDataGenerator = None

try:
    from .test_scheduler import TestScheduler
except ImportError:
    TestScheduler = None

try:
    from .visual_regression_executor import VisualRegressionExecutor
except ImportError:
    VisualRegressionExecutor = None

try:
    from .website_analyzer_agent import WebsiteAnalyzerAgent
except ImportError:
    WebsiteAnalyzerAgent = None

try:
    from .test_case_generator_agent import TestCaseGeneratorAgent
except ImportError:
    TestCaseGeneratorAgent = None

try:
    from .test_executor_agent import TestExecutorAgent
except ImportError:
    TestExecutorAgent = None

try:
    from .report_analyzer_agent import ReportAnalyzerAgent
except ImportError:
    ReportAnalyzerAgent = None

__all__ = [
    "EnhancedSeleniumExecutor",
    "EnhancedBusinessExecutor", 
    "EnhancedLogger",
    "TestDataGenerator",
    "TestScheduler",
    "VisualRegressionExecutor",
    "WebsiteAnalyzerAgent",
    "TestCaseGeneratorAgent",
    "TestExecutorAgent",
    "ReportAnalyzerAgent"
]
