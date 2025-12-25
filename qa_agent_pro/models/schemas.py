"""
Data schemas and models for QA Agent Pro
Defines data structures for test requests, results, and configurations
"""

from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field, validator
import uuid

class TestType(str, Enum):
    """Types of tests that can be executed"""
    FUNCTIONAL = "functional"
    INTEGRATION = "integration"
    VISUAL_REGRESSION = "visual_regression"
    PERFORMANCE = "performance"
    SECURITY = "security"
    API = "api"
    BUSINESS_VALIDATION = "business_validation"
    END_TO_END = "end_to_end"

class TestStatus(str, Enum):
    """Test execution statuses"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"

class Priority(str, Enum):
    """Test priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Severity(str, Enum):
    """Issue severity levels"""
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class TestRequest(BaseModel):
    """
    Test execution request model
    """
    test_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique test identifier")
    test_name: str = Field(..., description="Human-readable test name")
    test_type: TestType = Field(..., description="Type of test to execute")
    target_url: str = Field(..., description="Target URL for testing")
    priority: Priority = Field(default=Priority.MEDIUM, description="Test execution priority")
    
    # Test configuration
    configuration: Optional[Dict[str, Any]] = Field(default=None, description="Test-specific configuration")
    browser_config: Optional[Dict[str, str]] = Field(default=None, description="Browser configuration")
    viewport_size: Optional[Dict[str, int]] = Field(default=None, description="Browser viewport size")
    
    # Test data
    test_data: Optional[Dict[str, Any]] = Field(default=None, description="Test data for execution")
    form_data: Optional[Dict[str, Any]] = Field(default=None, description="Form data for testing")
    
    # Dependencies and requirements
    dependencies: List[str] = Field(default=[], description="List of dependent test IDs")
    requirements: List[str] = Field(default=[], description="List of requirement IDs being tested")
    
    # Scheduling
    scheduled_time: Optional[datetime] = Field(default=None, description="Scheduled execution time")
    timeout: int = Field(default=3600, description="Test timeout in seconds")
    max_retries: int = Field(default=3, description="Maximum retry attempts")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now, description="Request creation time")
    created_by: Optional[str] = Field(default=None, description="Test creator")
    tags: List[str] = Field(default=[], description="Test tags for categorization")

class TestStep(BaseModel):
    """
    Individual test step model
    """
    step_number: int = Field(..., description="Step sequence number")
    action_type: str = Field(..., description="Type of action (click, input, verify, etc.)")
    description: str = Field(..., description="Step description")
    element_selector: Optional[Dict[str, str]] = Field(default=None, description="Element selector information")
    input_data: Optional[str] = Field(default=None, description="Data to input")
    expected_result: Optional[str] = Field(default=None, description="Expected step result")
    
    # Execution results
    status: Optional[TestStatus] = Field(default=None, description="Step execution status")
    actual_result: Optional[str] = Field(default=None, description="Actual step result")
    execution_time: Optional[float] = Field(default=None, description="Step execution time in seconds")
    screenshot_path: Optional[str] = Field(default=None, description="Screenshot path if captured")
    error_message: Optional[str] = Field(default=None, description="Error message if step failed")

class TestScenario(BaseModel):
    """
    Test scenario model containing multiple test steps
    """
    scenario_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique scenario identifier")
    scenario_name: str = Field(..., description="Scenario name")
    description: str = Field(..., description="Scenario description")
    test_type: TestType = Field(..., description="Type of test scenario")
    priority: Priority = Field(default=Priority.MEDIUM, description="Scenario priority")
    
    # Steps and data
    steps: List[TestStep] = Field(default=[], description="List of test steps")
    test_data: Optional[Dict[str, Any]] = Field(default=None, description="Scenario test data")
    
    # Requirements traceability
    requirement_ids: List[str] = Field(default=[], description="Related requirement IDs")
    user_story_id: Optional[str] = Field(default=None, description="Related user story ID")
    
    # Execution metadata
    estimated_duration: Optional[int] = Field(default=None, description="Estimated execution time in seconds")
    tags: List[str] = Field(default=[], description="Scenario tags")

class TestResult(BaseModel):
    """
    Test execution result model
    """
    test_id: str = Field(..., description="Test identifier")
    test_name: str = Field(..., description="Test name")
    status: TestStatus = Field(..., description="Overall test status")
    start_time: datetime = Field(..., description="Test start time")
    end_time: Optional[datetime] = Field(default=None, description="Test end time")
    
    # Execution details
    total_steps: int = Field(default=0, description="Total number of steps")
    passed_steps: int = Field(default=0, description="Number of passed steps")
    failed_steps: int = Field(default=0, description="Number of failed steps")
    skipped_steps: int = Field(default=0, description="Number of skipped steps")
    
    # Results and artifacts
    step_results: List[TestStep] = Field(default=[], description="Detailed step results")
    screenshots: List[str] = Field(default=[], description="Captured screenshot paths")
    logs: List[str] = Field(default=[], description="Test execution logs")
    
    # Performance metrics
    execution_time: Optional[float] = Field(default=None, description="Total execution time")
    performance_metrics: Optional[Dict[str, Any]] = Field(default=None, description="Performance measurements")
    
    # Validation results
    business_validation_results: Optional[Dict[str, Any]] = Field(default=None, description="Business validation results")
    security_findings: List[Dict[str, Any]] = Field(default=[], description="Security test findings")
    visual_comparison_results: Optional[Dict[str, Any]] = Field(default=None, description="Visual regression results")
    
    # Error information
    error_message: Optional[str] = Field(default=None, description="Error message if test failed")
    error_details: Optional[Dict[str, Any]] = Field(default=None, description="Detailed error information")
    
    # Metadata
    environment: Optional[str] = Field(default=None, description="Test environment")
    browser: Optional[str] = Field(default=None, description="Browser used for testing")
    test_data_used: Optional[Dict[str, Any]] = Field(default=None, description="Test data used in execution")

class TestConfiguration(BaseModel):
    """
    Test execution configuration model
    """
    config_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Configuration identifier")
    config_name: str = Field(..., description="Configuration name")
    
    # Browser configuration
    browser: str = Field(default="chrome", description="Browser type")
    headless: bool = Field(default=False, description="Run browser in headless mode")
    viewport_width: int = Field(default=1920, description="Browser viewport width")
    viewport_height: int = Field(default=1080, description="Browser viewport height")
    
    # Timing configuration
    implicit_wait: int = Field(default=10, description="Implicit wait time in seconds")
    explicit_wait: int = Field(default=30, description="Explicit wait time in seconds")
    page_load_timeout: int = Field(default=60, description="Page load timeout in seconds")
    
    # Test behavior
    capture_screenshots: bool = Field(default=True, description="Capture screenshots during execution")
    screenshot_on_failure: bool = Field(default=True, description="Capture screenshot on test failure")
    continue_on_failure: bool = Field(default=False, description="Continue execution after step failure")
    
    # Environment settings
    base_url: Optional[str] = Field(default=None, description="Base URL for relative URLs")
    environment: str = Field(default="test", description="Test environment")
    
    # Advanced settings
    retry_failed_steps: bool = Field(default=True, description="Retry failed steps")
    max_step_retries: int = Field(default=2, description="Maximum step retry attempts")
    performance_monitoring: bool = Field(default=False, description="Enable performance monitoring")
    
    # Custom settings
    custom_settings: Dict[str, Any] = Field(default={}, description="Custom configuration settings")

class UserStory(BaseModel):
    """
    User story model for BRD analysis
    """
    story_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="User story identifier")
    title: str = Field(..., description="User story title")
    description: str = Field(..., description="User story description")
    
    # User story components
    user_role: str = Field(..., description="User role (as a...)")
    goal: str = Field(..., description="User goal (I want...)")
    benefit: str = Field(..., description="User benefit (so that...)")
    
    # Requirements
    acceptance_criteria: List[str] = Field(default=[], description="Acceptance criteria")
    priority: Priority = Field(default=Priority.MEDIUM, description="Story priority")
    story_points: Optional[int] = Field(default=None, description="Story points estimation")
    
    # Traceability
    epic_id: Optional[str] = Field(default=None, description="Parent epic ID")
    feature_id: Optional[str] = Field(default=None, description="Parent feature ID")
    
    # Status
    status: str = Field(default="open", description="Story status")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")

class BusinessRule(BaseModel):
    """
    Business rule model for validation
    """
    rule_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Business rule identifier")
    rule_name: str = Field(..., description="Business rule name")
    description: str = Field(..., description="Rule description")
    
    # Rule definition
    rule_type: str = Field(..., description="Type of business rule")
    conditions: List[str] = Field(default=[], description="Rule conditions")
    actions: List[str] = Field(default=[], description="Rule actions")
    
    # Validation
    validation_formula: Optional[str] = Field(default=None, description="Validation formula or expression")
    expected_outcome: Optional[str] = Field(default=None, description="Expected rule outcome")
    
    # Metadata
    priority: Priority = Field(default=Priority.MEDIUM, description="Rule priority")
    category: str = Field(default="general", description="Rule category")
    tags: List[str] = Field(default=[], description="Rule tags")

class FormField(BaseModel):
    """
    Form field model for form testing
    """
    field_name: str = Field(..., description="Field name")
    field_type: str = Field(..., description="Field type (input, select, textarea, etc.)")
    field_id: Optional[str] = Field(default=None, description="Field ID attribute")
    field_label: Optional[str] = Field(default=None, description="Field label")
    
    # Validation
    required: bool = Field(default=False, description="Field is required")
    validation_rules: List[str] = Field(default=[], description="Field validation rules")
    
    # Options for select fields
    options: List[str] = Field(default=[], description="Available options for select fields")
    
    # Test data
    valid_values: List[str] = Field(default=[], description="Valid test values")
    invalid_values: List[str] = Field(default=[], description="Invalid test values")
    boundary_values: List[str] = Field(default=[], description="Boundary test values")

class ValidationRule(BaseModel):
    """
    Validation rule model for business validation
    """
    rule_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Validation rule identifier")
    rule_name: str = Field(..., description="Validation rule name")
    rule_type: str = Field(..., description="Type of validation rule")
    
    # Rule definition
    field_name: str = Field(..., description="Field being validated")
    validation_expression: str = Field(..., description="Validation expression or pattern")
    error_message: str = Field(..., description="Error message for validation failure")
    
    # Rule configuration
    severity: Severity = Field(default=Severity.MEDIUM, description="Validation failure severity")
    enabled: bool = Field(default=True, description="Rule is enabled")

class PerformanceMetrics(BaseModel):
    """
    Performance metrics model
    """
    test_id: str = Field(..., description="Associated test identifier")
    timestamp: datetime = Field(default_factory=datetime.now, description="Metrics timestamp")
    
    # Timing metrics
    page_load_time: Optional[float] = Field(default=None, description="Page load time in seconds")
    dom_content_loaded_time: Optional[float] = Field(default=None, description="DOM content loaded time")
    first_contentful_paint: Optional[float] = Field(default=None, description="First contentful paint time")
    
    # Resource metrics
    total_requests: Optional[int] = Field(default=None, description="Total number of requests")
    total_size: Optional[int] = Field(default=None, description="Total page size in bytes")
    script_size: Optional[int] = Field(default=None, description="JavaScript size in bytes")
    style_size: Optional[int] = Field(default=None, description="CSS size in bytes")
    image_size: Optional[int] = Field(default=None, description="Image size in bytes")
    
    # Performance scores
    performance_score: Optional[float] = Field(default=None, description="Overall performance score")
    accessibility_score: Optional[float] = Field(default=None, description="Accessibility score")
    best_practices_score: Optional[float] = Field(default=None, description="Best practices score")
    seo_score: Optional[float] = Field(default=None, description="SEO score")
    
    # Custom metrics
    custom_metrics: Dict[str, Any] = Field(default={}, description="Custom performance metrics")

class SecurityFinding(BaseModel):
    """
    Security finding model
    """
    finding_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Security finding identifier")
    test_id: str = Field(..., description="Associated test identifier")
    finding_type: str = Field(..., description="Type of security finding")
    
    # Finding details
    title: str = Field(..., description="Finding title")
    description: str = Field(..., description="Finding description")
    severity: Severity = Field(..., description="Finding severity")
    
    # Location information
    url: Optional[str] = Field(default=None, description="URL where finding was discovered")
    element: Optional[str] = Field(default=None, description="Element associated with finding")
    parameter: Optional[str] = Field(default=None, description="Parameter associated with finding")
    
    # Evidence
    evidence: Optional[str] = Field(default=None, description="Evidence of the finding")
    screenshot_path: Optional[str] = Field(default=None, description="Screenshot evidence path")
    
    # Remediation
    recommendation: Optional[str] = Field(default=None, description="Remediation recommendation")
    
    # Metadata
    discovered_at: datetime = Field(default_factory=datetime.now, description="Discovery timestamp")
    false_positive: bool = Field(default=False, description="Marked as false positive")

class VisualComparisonResult(BaseModel):
    """
    Visual comparison result model
    """
    comparison_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Comparison identifier")
    test_id: str = Field(..., description="Associated test identifier")
    
    # Image information
    baseline_image: str = Field(..., description="Baseline image path")
    current_image: str = Field(..., description="Current image path")
    diff_image: Optional[str] = Field(default=None, description="Difference image path")
    
    # Comparison results
    overall_match: bool = Field(..., description="Images match overall")
    similarity_score: float = Field(..., description="Similarity score (0-100)")
    
    # Detailed metrics
    ssim_score: Optional[float] = Field(default=None, description="Structural similarity score")
    pixel_difference_percentage: Optional[float] = Field(default=None, description="Pixel difference percentage")
    mse_score: Optional[float] = Field(default=None, description="Mean squared error score")
    
    # Differences found
    differences_count: int = Field(default=0, description="Number of differences found")
    differences_details: List[Dict[str, Any]] = Field(default=[], description="Detailed difference information")
    
    # Configuration used
    comparison_settings: Dict[str, Any] = Field(default={}, description="Comparison settings used")
    
    # Metadata
    comparison_time: datetime = Field(default_factory=datetime.now, description="Comparison timestamp")

# Utility functions for model validation and conversion

def validate_test_request(data: Dict[str, Any]) -> TestRequest:
    """
    Validate and convert dictionary to TestRequest model
    
    Args:
        data: Dictionary containing test request data
        
    Returns:
        Validated TestRequest instance
    """
    return TestRequest(**data)

def validate_test_result(data: Dict[str, Any]) -> TestResult:
    """
    Validate and convert dictionary to TestResult model
    
    Args:
        data: Dictionary containing test result data
        
    Returns:
        Validated TestResult instance
    """
    return TestResult(**data)

def convert_model_to_dict(model: BaseModel) -> Dict[str, Any]:
    """
    Convert Pydantic model to dictionary
    
    Args:
        model: Pydantic model instance
        
    Returns:
        Dictionary representation of the model
    """
    return model.dict()

def convert_models_to_json(models: List[BaseModel]) -> str:
    """
    Convert list of Pydantic models to JSON string
    
    Args:
        models: List of Pydantic model instances
        
    Returns:
        JSON string representation
    """
    import json
    return json.dumps([model.dict() for model in models], default=str, indent=2)
