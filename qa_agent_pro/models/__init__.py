"""
Models package for QA Agent Pro
Contains data models and schemas for the testing framework
"""

__version__ = "1.0.0"
__author__ = "QA Agent Pro Team"

from .schemas import (
    TestRequest,
    TestResult,
    TestConfiguration,
    UserStory,
    BusinessRule,
    TestScenario,
    TestStep,
    FormField,
    ValidationRule,
    PerformanceMetrics,
    SecurityFinding,
    VisualComparisonResult
)

__all__ = [
    "TestRequest",
    "TestResult", 
    "TestConfiguration",
    "UserStory",
    "BusinessRule",
    "TestScenario",
    "TestStep",
    "FormField",
    "ValidationRule",
    "PerformanceMetrics",
    "SecurityFinding",
    "VisualComparisonResult"
]
